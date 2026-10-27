# gstack browser, design and QA source comparison

Status: preliminary source findings, not an adoption decision. The user requested a
future-state assessment before further implementation. Candidate adoptions below remain
deferred. No skill changes or upstream runtime were installed; the isolated comparison-board
prototype is uncommitted and untested. Read the future-state assessment before acting.

Observed October 27, 2026. Upstream: `garrytan/gstack` at
`d9b0d60082cca70d41522206b4301d790236f451`, version 1.91.267.
Local assessment base: `6741ce1`, 45 skills. This note is a read-only research lane;
its recommendations are not a record of implemented changes.

The upstream [MIT license](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/LICENSE)
is Copyright 2026 Garry Tan. No upstream text, code, assets or tests were copied or run.
Setup, browser daemons, cookies, paid generation, tunnels and accounts were not exercised.
Implementation presence below comes from source inspection, not measured runtime quality.

## Strongest useful improvements

1. Build a small, original screenshot/variant comparison artifact at `web-app-design`.
   gstack ships this machinery; our controlled-comparison procedure does not. This is a
   complete bounded tool opportunity with no daemon, provider or new account requirement.
2. Generalize `app-verifier` records to the app's native CLI, API and background-job surfaces.
   Keep a real browser mandatory when the claimed outcome is a browser journey, while no
   longer treating every application as a website. This is a portability refinement.
3. Keep rendered-design probes, reusable browser-flow execution, and deterministic motion
   capture as explicit machinery gaps. Our procedures cover much of their intent, but that
   does not supply the corresponding reusable executable tools.

## Capability matrix

| Outcome | Upstream implementation evidence | Local owner and actual capability | Disposition |
| --- | --- | --- | --- |
| Drive a browser through repeatable named steps | `browse/src/browser-manager.ts`, `read-commands.ts`, `write-commands.ts`, `meta-commands.ts`; BROWSER driver/fallback contract | Browser capability comes from the active harness or a consuming project's rig; catalog has no general browser CLI/daemon | Gap, do not build a second browser engine now |
| Capture a responsive screenshot set | `meta-commands.ts` responsive case sets three viewports, writes PNGs and restores the original viewport on the successful path | `fit-surface` describes a measured matrix; graph checker has only graph-specific captures | Partial local coverage; a general capture helper is a separate tool gap |
| Inspect rendered page structure | `meta-commands.ts` ux-audit returns bounded headings, navigation, controls and text blocks; it leaves behavioral interpretation to the agent | `fit-surface` and `web-app-design` ask for DOM evidence; no general executable page probe | Gap, not equivalent to a source regex scan |
| Detect static and rendered design tells | `lib/design-lint/index.ts`, static parser/rules, render.ts, render-probe*.ts and rendered PNG sampling | `deslop-ui` ships a source tell scanner; `fit-surface` specifies rendered evidence; graph-specific checks cover their own artifact | Retain local source scanning; rendered lint remains a real tool gap |
| Present design alternatives and collect human preference | `design/src/compare.ts` embeds image data, renders choice/feedback controls and posts feedback; `gallery.ts` lists historic variants; `design-shotgun` archives earlier feedback before the current board | `web-app-design/references/design-synthesis.md` has controlled comparison but no board builder; film frame comparison has a different output | Adopt bounded original board machinery at web-app-design |
| Generate and evolve design images | `design/src/variants.ts`, `generate.ts`, `evolve.ts`, `receipted-fetch.ts` use external generation plus per-image status | Existing image-generation tools under user-selected provider authority, with cleared assets and source checks | Retain provider selection; reject importing the default model/service policy |
| Run QA without a webpage | `docs/qa-without-a-webpage.md`, `qa-only/SKILL.md` surface selection and native functional report paths | `app-verifier` is a browser-oriented proven record; steps assume routes/views | Adopt native-surface record guidance; no need for another broad QA entry point |
| Preserve exploration evidence under an executable deadline | `lib/qa-deadline.ts`, `bin/gstack-qa-deadline`, deadline guide; non-overwriting receipt, supervised dispatch and explicit cleanup limits | Task records and existing tool timeouts; no shared cross-probe deadline supervisor in catalog | Gap; prose time budgets alone do not close it |
| Codify a repeated browser flow and replay a fixture | BROWSER browser-skills anatomy; bundled HN script, SDK, fixtures and parser tests; `browser-skill-commands.ts` dispatch | `app-verifier` writes exact project-owned actions; it does not supply a generic browser-flow runtime | Retain project-native tests first; runtime gap remains for repeated unsupported flows |
| Rebuild an approved still and export a deterministic loop | `design-motion/SKILL.md` and motion capture/encode tools expose still, frames, mask and timing artifacts with seam/rest/overflow checks | `motion-film` includes time-purity guidance, contact sheets, export probe and decoded-pixel comparison; no reusable HTML fake-clock capture engine | Retain seekability/pixel proof; capture/encode parity remains partial |
| Make searchable authored graph diagrams | Upstream includes diagram-render HTML and a build path | `diagram-design` already ships authored graph validation, standalone viewer, tracing/comparison and export tools | Retain our existing owner; no evidence that a replacement is needed |
| Pair remote agents or import real browser sessions | Remote-browser guide, scoped tokens, cookie-import and side-panel/PTY source | Not a catalog feature; consuming harness can expose browser tools within its own authority | Reject for this harvest; materially different security and lifecycle scope |

The bounded board is useful because a human can compare the actual cleared artifacts and
return a durable selection. It should not generate images, decide visual quality, claim a
usability result, or treat feedback as authority to publish or spend money.

## Small complete board proposal

Owner: `web-app-design`, alongside the controlled-comparison reference. Use the standard
library to build one self-contained HTML file from a small declared set of labeled raster
screenshots. A manifest should name the comparison question, source revision, viewport,
theme/state and each input image's SHA-256. Include the current surface as a baseline where
available. Keep screenshots cleared and private when the target is private.

The page can present keyboard-accessible selection and notes, then download a JSON decision
that names the exact manifest and image hashes. Ratings are optional and should not pretend
to measure quality. A static file and local download are sufficient; a server, daemon,
history database, account integration and generation endpoint are unnecessary here.

Acceptance checks:

- Label/title/notes text remains inert, and the generated page contains no remote assets.
- Only supported bounded image inputs are accepted; failure preserves an existing output.
- Originals remain unchanged and the manifest binds the exact image bytes and source scope.
- A browser can select an option by keyboard and export matching decision JSON offline.
- The board works at narrow and wide widths, has named controls and visible focus, and
  exposes a useful no-script comparison when selection/export cannot run.
- A changed source image or stale feedback cannot silently approve a replacement image.
- Generation/receipt success is reported separately from human choice and rendered proof.

Maintenance cost is one small builder, a bundled HTML/JS asset if size warrants, a few
input-boundary/export tests and an optional existing-browser fixture check. No new runtime
service or package is needed. This is original implementation from a public mechanism,
not a port of gstack's full design session system.

## Native verification record proposal

Extend `app-verifier` at its existing owner rather than adding a duplicate `qa` skill.
Choose surfaces from the product: browser, CLI, API, worker or mixed. Use documented local
commands and synthetic isolated fixtures. For CLI record valid/invalid input, output and
exit status; for APIs record request/response contracts; for asynchronous work record the
observable completion, retry/duplicate and cleanup behavior that the task needs.
A command's zero status is not proof that a job reached its final state. Preserve current
no-real-credential, no-live-data and no-deploy boundaries, owned-process cleanup, cold-run
proof and explicit blocked/unmapped entries. Do not import mandatory regression-test
creation; the user's test-value policy remains authoritative.

A tool that supervises an exploration deadline is a distinct future change. Its minimum
contract must preserve the child status, separate guard metadata from child output, refuse
late starts, avoid shell re-evaluation, and terminate only owned contained processes. It
cannot undo an accepted server request or reliably stop a detached process merely by killing
its client. The upstream guide states these limits; no cross-platform parity is established.

## What to retain and reject

Retain our current source-grounded, fixture-first verification and controlled comparison.
Our motion and fit procedures already distinguish preview, rendered and export evidence.
Upstream's before/after screenshot and stable-state practices support these existing owners;
no additional generic reminder is needed merely to create a diff.

Reject adopting upstream's house aesthetic bans as universal correctness rules. The lint's
own rule/tier documentation mixes accessibility/correctness with house style. Our target's
DESIGN.md, tokens and supported behavior must remain the authority. Pixel measurements and
semantic failures can be evidence; a particular gradient, font or card pattern is not a
universal defect. The upstream lint also documents omitted rules and skipped render reasons;
never call a clean static run complete UI acceptance.

Reject transferring cookie import, real signed-in browser control, tunnels, PTY injection,
model selection, outside reviews or account setup under an ordinary source-harvest request.
The machinery exists, but each changes data scope and maintenance burden.

## Browser and data-transfer boundaries

The current browser guide prefers Aside and treats gstack's Bun/Playwright daemon as its
fallback. Its driver contract says to detect rather than install, own only task tabs, stay
on named origins, keep credentials out of the agent and treat returned page content as
untrusted. Local is not necessarily disposable data; our existing user/runtime rules must
remain stronger than any upstream blanket local-action permission.

The [privacy guide](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/privacy.md)
distinguishes opt-in telemetry, default update checks, outside reviews and functional state.
Do not equate telemetry off with no off-machine work. The inspected design receipted-fetch
wrapper calls an external API and treats receipt-write failure as warning/proceeding;
configured credentials are described as consent in its receipt. That convention does not
supply this user's provider or asset-transfer authority.

The browser-skills runtime has per-spawn scoped tokens, environment filtering, output caps
and timeout behavior described in BROWSER.md. It still executes authored scripts; this is
not proof of an OS sandbox. Remote browser docs describe separate local/tunnel listeners,
a command allowlist and token revocation. These are source-described protections, not an
independent security certification or an executed penetration test.

## Coverage and limits

All paths below refer to the pinned upstream revision. Depth is deliberately explicit.
Generated SKILL preambles were inventoried rather than repeatedly read as distinct behavior.

| Material | Depth inspected |
| --- | --- |
| BROWSER.md | Complete heading map; Aside contract, browser-skills anatomy/trust/output, responsive screenshot, screenshot/PDF, UX-audit and source-map sections |
| docs/BROWSER_INTERNALS.md | Lifecycle and browser/sidebar/security sections; not every linked historical design document |
| docs/privacy.md | Full current guide |
| docs/qa-without-a-webpage.md | Full current guide |
| docs/reference-qa-deadlines.md | Full current guide |
| docs/REMOTE_BROWSER_ACCESS.md | Heading map, security model and pairing/scope sections |
| docs/design-lint.md | Heading map; usage/output/tier, rule table samples and explicit limitation sections |
| browse/SKILL.md | Metadata/heading map; own browser purpose, mode, report and exclusions sections |
| qa-only/SKILL.md | Metadata/heading map; selected surfaces, artifacts, native/browser split and reporting/test-value sections |
| qa/SKILL.md | Metadata/heading map; fix/reproduce/regression/final-check section samples |
| design-shotgun/SKILL.md | Metadata/heading map; concept confirmation, per-image generation status, preserved current-round files and board/feedback sections |
| design-motion/SKILL.md | Metadata/heading map; still fidelity, capture contract, checks and export sections |
| design-review, design-html, design-consultation, plan-design-review SKILL.md | Metadata/heading inventory; selected design setup/audit/output sections only |
| ios-qa, ios-design-review, make-pdf, document-generate, scrape, skillify, open-gstack-browser, connect-chrome, setup-browser-cookies and browser-skills/hackernews-frontpage SKILL.md | Entry-point metadata/heading inventory; no implementation or live-device claim |
| browse/src/meta-commands.ts | Responsive and ux-audit implementation sections |
| browse/src/media-extract.ts | Data model and extraction entry path |
| browse/src/browser-skill-commands.ts | Dispatch/interface sections |
| design/src/compare.ts | Builder/input embedding and feedback controls/transport sections |
| design/src/gallery.ts | Session/variant inventory and file preservation sections |
| design/src/approval.ts | Approval interface/source selection entry sections |
| design/src/receipted-fetch.ts | Full short wrapper |
| lib/design-lint/index.ts and render.ts | Public lint orchestration and render dispatch/status entry sections |
| lib/design-lint/render-probe-quality.ts | Quality probe entry and rhythm/padding implementation samples |
| lib/qa-deadline.ts | State/receipt validation entry sections; platform containment not fully audited |
| bin/gstack-motion-capture.ts and motion encode entry | Capture interface/output/ownership section inventory; no executed capture |
| package.json | Runtime/dependency/script inventory: Bun, patched Playwright, image/PDF and provider libraries |
| Historic browser/design incident plans and complete test corpus | Deferred: not required to justify the bounded board or native-record improvements |

Nearest local owners inspected: complete `app-verifier` and `fit-surface` entry points;
`web-app-design` entry point and controlled-comparison reference; `ui-motion` and
`motion-film` entry/reference/tool sections; diagram viewer contract and fixture checker.
The catalog already has graph-specific browser verification and film-specific image
comparison, not general UI artifact approval machinery.

Pinned implementation links for parent verification:

- [Comparison board](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/design/src/compare.ts)
- [Design selection workflow](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/design-shotgun/SKILL.md)
- [Browser command implementation](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/browse/src/meta-commands.ts)
- [Design lint orchestrator](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/lib/design-lint/index.ts)
- [Native QA guide](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/qa-without-a-webpage.md)
- [Deadline contract](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/reference-qa-deadlines.md)
- [Motion workflow](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/design-motion/SKILL.md)

## Process lessons

The generated preambles make role files look much larger than their unique behavior. Start
with their own section indices, then inspect the implementation that supplies a proposed
capability. Several initial wide reads clipped combined output; relevant QA artifact and
report sections were recovered in bounded reads before using them. File absence from a
skill's scripts directory matters: procedural overlap is not executable parity.
