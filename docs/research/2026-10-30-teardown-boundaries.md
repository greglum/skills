# Teardown: extend, create, or split?

Implementation follow-up: [mechanism path and offline example](2026-10-30-teardown-implementation.md).
The assessment below records the initial decision before implementation was authorized.

October 30, 2026, Pacific/Honolulu. Assessment of the linked Elvar article and the
nearest catalog owners. Base: `main`, `74546b5d794d70d509650c6fb7f4a3d9899d1b4c`.
The root research session owns this isolated worktree's documentation changes.
The shared checkout has unrelated edits, including research and recovery work, and was
left untouched. No catalog sweep, skill implementation, installation or publication.

## Recommendation

Extend `system-anatomy` with a conditional mechanism path first. Keep its short main
procedure and put mechanical modeling detail in a focused reference. Keep film direction,
sound and encoded-video delivery in `motion-film`. Keep relationship graphs in
`diagram-design`. These are already separate outcomes with separate checks.

Teardown exposes a real tooling gap: our anatomy bundle ships a procedure and references;
Teardown ships a runtime, mathematical examples, a bundler and frame capture. Adding prose
would improve instructions but would not close that gap. A bounded mechanism example and
build path would be the next complete capability slice, after choosing that work.

| Option | Decision now | When it becomes the right choice |
| --- | --- | --- |
| Extend the existing skill | Recommended | Same reader goal: explore parts and understand their behavior; deeper modeling is conditional detail |
| Create `mechanism-simulator` | Defer | Users need a separately requestable quantitative modeling workflow, with its own input contract, numerical checks and reusable runtime |
| Split existing skills | Defer | Real tasks show one owner serving incompatible goals or repeatedly loading irrelevant procedures; define and test the handoff before extraction |

A fresh catalog would still separate interactive explanation, graph explanation and film
delivery. It would distinguish illustrative movement, kinematic models and predictive
simulation more clearly within the interactive owner. It would not reproduce Teardown's
combined simulator, soundtrack, video and deployment workflow as one new entry.

## Source coverage and rights

Seed: [Elvar's post](https://x.com/elvar_official/status/2116174609355571402), published
October 30, 2026. Article title: *How I Turn Any Machine Into a 3D Simulator You Can Take
Apart*. Actual linked Article ID: `2116115649856430080`, distinct from the containing post.

| Source or route | Coverage and limits |
| --- | --- |
| Official X oEmbed | Retrieved matching author/status and link-only body; not an Article review |
| [FxEmbed public extraction](https://api.fxtwitter.com/2/status/2116174609355571402) | Retrieved all 94 body blocks and 29 entities, including embedded prompt blocks; secondary provenance |
| Direct reader and exact-ID/author-title searches | Reader cache misses; no author-published body copy found in search |
| In-app browser | Unavailable: local browser use disabled in Work settings |
| Native Safari | Read the first-party article from opening through nine steps, bonus and closing repository link; two long prompt nodes clipped in accessibility text were recovered from the secondary entities |
| Article media | Captions inspected; videos and cover not reviewed for visual quality, timing or performance |
| [Teardown repository](https://github.com/elvarofficial/teardown/tree/e7e668cd44f48ba79a3c575e9f55c7e194d26eef) | Pinned source inspection described below; no dependency install, build, browser execution or render |
| [Visual Learning](https://visual-learning.app/) | Gallery headings and simulator links read in Safari; individual machines not exercised |

Teardown revision `e7e668cd44f48ba79a3c575e9f55c7e194d26eef`, commit dated October 30,
2026, has an MIT license naming elvarofficial and whaleyxbt. Read its README, entrypoint,
package manifest, license, bundler, capture setup, paths, shader warm-up, V8 kinematics,
Jansen solver, Cessna geometry parameters, sample provenance list, and selected V8 live
and console sections. This is selected-path inspection, not a full repository audit.

Its credited claude-motion and Barty-Bart sources are provenance leads, not independently
audited upstream implementations in this round. Sample CC0 claims were read in the bundled
source list; individual Freesound terms were not checked. No code, prompts, fonts, media or
sample assets were copied. Article/media rights and living documentation reuse rights are
unestablished. Any future adaptation must preserve applicable licenses and separately check
dependency and asset notices. A build setting that strips comments is not a license grant.

The gallery's older guide and other machine pages were deferred as unrelated expansion.
The article's installation and deployment commands were read as source content, not run.

## Claims and independent checks

| Claim and locator | Evidence and limits | Verdict and local consequence |
| --- | --- | --- |
| Three machines, an offline build path and capture machinery; article setup and repository README | Pinned `sims/` has three shared models and live/film entries; `build.mjs` inlines scripts, fonts and CSS; capture steps explicit times | Implementation exists by inspection. Runtime, actual byte size and offline behavior remain unverified. Record a functional local gap |
| One model keeps parts and readouts aligned; article Steps 3 and 4 | V8 console imports pressure/volume/valve functions from `kin.js`; local anatomy Step 3 already requires shared state | Supported design mechanism, already covered in principle. Agreement does not establish physical accuracy |
| Any machine can use one input; article Step 3 and upstream rules | Examples are deliberately constrained mechanisms. [NASA's modeling definitions](https://public.ksc.nasa.gov/mns/ms-definitions/) distinguish model assumptions, intended use and domains of validation | Useful simplification, unsupported universal rule. Declare independent inputs and constraints rather than forcing one degree of freedom |
| Real numbers make the simulation truthful; article Steps 2 and 3 | V8 pressure code is an explanatory polytropic/burn approximation; [NASA verification guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html) distinguishes implementation checks and calculation accuracy | Mixed. Numerical readouts need sources, units, assumptions, tolerances and a stated use. Synchronized displays alone are insufficient |
| A 201 mm rack drives a 32-tooth, module-4 mm pinion exactly 180 degrees; Step 3 | Independent arithmetic: pitch radius 64 mm; half-turn travel is 64 pi = 201.06193 mm. 201 mm gives about 179.94455 degrees | Approximately correct. Do not adopt the exactness claim or treat these as verified Cessna dimensions |
| Automatic tours return after 25 seconds; Step 7 | V8 live source defines a 25-second idle interval. [W3C Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide/) requires persistent user control for applicable moving content | Mechanism exists, adoption rejected. Preserve our opt-in, pausable tours and reduced-motion behavior; do not infer a complete upstream accessibility audit |
| Shader warm-up and quality steps prevent freezes; Step 7 | Source contains warm-up and quality-tier mechanisms. Article's 15-to-75 fps comparison has no inspected measurements or device protocol | Supported feature existence, unverified performance and universal guarantee. Measure on a named device before claiming benefit |
| Seeked capture cannot drop frames; Step 8 | Capture explicitly seeks frames, waits for readiness, screenshots and invokes an encoder | Avoids dependence on real-time screen recording. Does not guarantee all frames, correct simulation, successful encoding or final playback |
| Under 1 MB restores X link cards; Step 9 | Author anecdote; independent search found inconsistent secondary thresholds; attempted official troubleshooting page unavailable | Unverified threshold. Do not add a universal payload budget or card guarantee |
| Millions of views prove people watch longer; opening and Step 4 | No inspected watch-time denominator, comparison design or analytics export; author is promoting their skill/site | Unsupported causal inference. Do not use it to choose packaging, predict engagement or claim learning gains |

Independent searches covered simulation verification/validation, motion controls, exact
article identity, Jansen parameter provenance and X card limits. The parameter search did
not provide a usable authoritative dimensions source; card-limit results were conflicting
secondary material and were not adopted. NASA's CFD-specific procedures are not imposed
on a small explainer; the relevant distinction is consistency versus model validity.

## Capability comparison

| Outcome | Teardown implementation | Closest local owner | Local coverage and decision |
| --- | --- | --- | --- |
| Explore parts, layers and cutaways | Three worked machines plus shared stage/runtime | `system-anatomy` Steps 1 to 3 and craft reference | Procedural coverage; retain owner, gap in reusable working machinery |
| Change a physical input and read consistent quantities | Pure V8/Jansen math, machine-specific state and console | `system-anatomy` shared-state rule | Instructions only; gap in explicit model assumptions, tolerances and numerical proof |
| Build a portable interactive page | `sims/build.mjs`, local dependency resolution and inlined assets | `system-anatomy` offline delivery rules | Instructions only; no equivalent bundled anatomy builder |
| Render a deterministic film and review frames | `capture.mjs`, timeline files, sound code and review-sheet utilities | `motion-film`, seekable-simulation references, contact-sheet/probe/compare tools | Partial tooling plus procedure; retain film owner. No bundled generic anatomy-scene capture runtime |
| Explain ordinary architecture relationships | Not Teardown's main job | `diagram-design`, graph generation and viewer assets | Existing distinct owner; retain |
| Degrade visual quality on slow graphics hardware | V8 live quality tiers and shader warm-up | Anatomy requires a useful non-WebGL view; no quality-tier runtime | Runtime gap if true 3D delivery is selected, not evidence for mandatory WebGL |

## Candidate dispositions

Assessment-only for skill design: no skill behavior was changed. Gaps name proposed work
rather than claiming that new prose implements an engine. Counts: 1 navigation adoption,
3 gap, 3 retain, 3 reject.

1. **Gap:** physical-model contract in `system-anatomy`. Add a conditional mechanism
   reference for declared inputs/constraints, parameter provenance, units, approximate versus
   measured quantities, valid ranges and analytical checks. Route it from Steps 1 and 3.
   Accept when an explanatory linkage cannot present invented dimensions or approximate
   pressure as measured data, while a software anatomy task avoids mechanical detail.
2. **Gap:** repeatable mechanism creation in `system-anatomy`. Smallest useful slice: one
   worked linkage, separable numerical model, accessible native controls, selected-part
   inspection, local build and useful fallback. Check a hand-computed pose, intermediate
   constraints, reset, offline requests and keyboard use. A reference alone does not close it.
   Choosing an original implementation versus licensed adaptation remains open; either adds
   runtime/dependency maintenance and needs a concrete delivery task.
3. **Gap:** reusable simulator-to-film capture. Owner `motion-film` if video is requested.
   Accept a content-bound model/parameter/asset revision and explicit-time render interface,
   then compare out-of-order seeks and inspect the encoded artifact. Reuse an existing
   project renderer before adapting another capture stack; no cross-bundle install dependency.
4. **Retain:** shared state, source distinctions and assembled/exploded identity in anatomy.
   Read the whole owning skill, craft and provenance references. They already cover those
   invariants; repeating them would add no decision or check.
5. **Retain:** film ownership in `motion-film`. Its procedure already covers seekability,
   readiness, stateful simulations, captures, encoded playback and audio verification.
6. **Retain:** separate graph ownership in `diagram-design`. Its artifact and reader question
   differ from a spatial mechanism; reviewed its workflow entry, skill and bundled tool inventory.
7. **Reject:** new Teardown-shaped catch-all skill now. It duplicates anatomy and film
   triggers and adds rendering, audio and deployment to one invocation without a new local need.
8. **Reject:** physical split or rename now. The authoring guide already distinguishes
   independent outcomes from same-job variants. No observed consumer needs a new installation
   boundary; no evidence that a split improves selection, speed, cost or quality.
9. **Reject:** mandatory pale styling, automatic idle restart, one-input universality,
   universal payload limits and engagement promises. These are examples, preferences or
   unverified claims, and some conflict with existing user-control and subject-led design rules.
10. **Adopt:** surface the existing `system-anatomy` owner in the README task table.
    Its parts-and-behavior outcome was absent from that table while graph and film owners
    were present. This improves navigation without adding a competing trigger or skill.

## Proposed boundary and next complete move

Keep the current public names. Improve the anatomy bundle internally before changing the
catalog. Its main entrypoint should select only the needed detail: general interaction and
craft today, a mechanism reference for mechanical models, and optional tools when supplied.
No shared runtime package or new mandatory dependency is justified by this assessment.

For a future simulation-specific skill, require a clearer contract than "make an interactive
explainer": mechanism specification and parameter provenance in; model, equations, validated
range, numerical evidence and runnable artifact out. It should finish without loading film
production or generic software anatomy. Keep a demonstration model distinct from a validated
predictive model. This is the extraction criterion, not a claim that we have established demand.

If extracted later, move the canonical mechanical procedure and tooling rather than copying
them; narrow anatomy's description, add both workflow routes, update callers and migrations,
and verify each bundle alone. Hand off model revision, inputs, units, assumptions, selected
state, render interface and asset rights. A reference is internal modularity; another skill
is a discovery and installation contract, with additional maintenance.

## Changes and validation

Only this report, its source-index/author-registry entries and a README task-entry row changed.
README routes to the existing portable anatomy bundle, preserving the public guide's policy
against links into private research archives. No skill, tool, dependency or installed file changed.

PASS: `sh scripts/verify.sh`, exit 0, using the repository's existing runner and defaults
at normal OS priority. This covers the catalog validator and the bundled test suites.
Expected error messages from rejected-input fixtures did not fail the suites.
PASS: independent rack/pinion arithmetic reproduced the approximation noted above.
PASS: final documentation validator and whitespace checks, recorded after the final edit.
No tests were added, removed or weakened for this documentation-only assessment.

Behavioral comparison, automatic selection, numerical solver trials, upstream execution,
device performance, encoded video review and publication are NOT RUN. No behavioral
improvement is claimed. Reader access to the Article and gallery was recovered through Safari;
in-app browsing and the direct reader route remained UNAVAILABLE. No required check failed.

## Process lessons and recheck triggers

Official embed success exposed only a link. The secondary Article entities were necessary to
read embedded prompts. Native Safari then recovered the first-party body despite the disabled
in-app browser. Two accessibility nodes clipped; their missing text was recovered explicitly,
not treated as a complete primary read. Video playback remains separate from text coverage.

Searching the catalog by artifact outcome prevented a duplicate generic explainer. Reading
actual upstream files prevented the opposite mistake: treating matching instructions as
feature parity. Packaging should follow the repeatable outcome and tooling owner.

Recheck when a real simulator build is requested, a second modeling task exposes a distinct
entry contract, an upstream revision changes the runtime, or independent performance/learning
evidence appears. Source recovery lessons already have an existing owner and correction report;
no new recovery rule or general skill-research procedure was added this round.

Integration into the shared checkout is pending its current owner's coordination. No commit,
push, PR, merge, installation, deployment or upstream execution was requested or performed.
