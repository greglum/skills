# Seven web development tools

November 6, 2026 Pacific. Focused URL assessment and local harvest in a detached clone
at `1bde7405772f04a285ee2d4d1929517ad88090bc`. Recovered in the November 14
skills batch.

## Source coverage

- **Seed.** kiosa (@thegreatest_sv), November 6, 2026 at 18:19 UTC. The direct web
  reader returned 403. The sandboxed helper could not resolve either API. Approved
  network access recovered a partial [official embed](https://publish.x.com/oembed?url=https%3A%2F%2Fx.com%2Fthegreatest_sv%2Fstatus%2F2118770137646162218&omit_script=1)
  and a complete [FxEmbed text extraction](https://api.fxtwitter.com/2/status/2118770137646162218).
  The in-app browser was unavailable. Safari showed the first-party body from the
  opening through all seven entries and the closing question. Exact-ID search
  returned no author copy. The seed is a long post. Its quote contains a separate
  Article. Post and media rights are unestablished. [Original post](https://x.com/thegreatest_sv/status/2118770137646162218)
- **Links.** All seven linked repositories were read at the pins below. The
  [Bolt vanity link](https://t.co/OcWodjCPRC) resolves through bolt.diy to the same
  repository. The embed's [shortened link](https://t.co/kVenrl2ByH) resolves to the
  June 3 quoted post, which is separate from the seven-entry body.
- **Clip.** Sampled eleven visual frames across the 21.8-second attachment. They
  show a filmed monitor moving through a portfolio-like site with visible overlays.
  The sample supplies no controlled baseline, end-to-end build duration or verified
  tool attribution. Audio and the intervening frames were outside the inspection.
  [Original attachment](https://x.com/thegreatest_sv/status/2118770137646162218/video/1)
- **Quote.** Read the evidence-bearing sections from secondary extraction of the
  June 3, 2026 Article. Its headline claims a sale, but the fact-check section
  describes the dollar figure as an estimate of output value. Neither establishes
  a sale, a repeatable delivery time or the quoted pricing. The direct reader
  returned 403 for the quote. The two skill links establish the projects exist.
  The Drive file, embedded media, prompt examples, design galleries, account
  setup, pricing and deployment instructions were deferred. None is needed to
  verify the seven tools' capabilities, and no independent transaction record was
  available. Replies and profile links are outside scope.
  [Quoted post](https://x.com/thegreatest_sv/status/2062248524486492308),
  [Anthropic frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design),
  [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)

## Capability comparison

Read the pinned READMEs, license evidence and selected files. Dates are commit
dates in UTC. No upstream tool was installed or exercised. The dispositions
apply to catalog ownership, with coverage scoped to the outcome in each row.

| Tool, pin, and rights | Shipped capability and constraints | Local evidence and disposition |
| --- | --- | --- |
| [Bolt.diy](https://github.com/stackblitz-labs/bolt.diy/tree/353b44c8f386aeb15abdf277515d78ff50f7578e), Oct 14, MIT. WebContainers have separate commercial terms. | `app/lib/webcontainer/index.ts` boots the browser runtime. `app/lib/stores/workbench.ts` implements ZIP export. The workspace combines prompt-driven editing, preview and export. Model access requires separate provider setup. | `web-app-design` ships offline reference lookup and variant review, plus instructions for working in the project. It ships no browser IDE, provider runtime or deployment path. **Reject** a bundled IDE. That would create another development environment for an unrequested workflow. |
| [shadcn/ui](https://github.com/shadcn-ui/ui/tree/42f3bb63b46a69e52a24bd005cdc9ec15ba7a7b9), Nov 6, MIT. Third-party registry items keep their own rights. | The registry ships editable source, and `packages/shadcn/src/commands/add.ts` drives addition to the receiving project. The Base UI button is a concrete example of the implementation. | `web-app-design/references/sites/20-shadcn-ui.md` already routes compatible projects to the upstream component tooling, preserves existing primitives, and requires runtime verification. Local coverage is guidance. **Retain** that division of ownership. |
| [21st.dev Magic MCP](https://github.com/21st-dev/magic-mcp/tree/6b5299e8a83ceffa73d4fc4e148905bb3eeeeb55), Sep 9, ISC. Component, preview and service rights are separate. | `src/index.ts` proxies stdio messages to the hosted MCP endpoint. The current service supports catalog discovery and retrieval, with hosted generation gated separately. The repo is compatibility code. [Current service guide](https://21st.dev/mcp) | The existing 21st.dev reference already covered stack fit, item rights and permissions. It omitted the legacy proxy and current destination. The bundled `design_reference.py` reads local recipes and offers no hosted search or generation. **Adopt** the reference correction without integrating the service. |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp/tree/404be8eb89abecff77a55152b6d843d140c78372), Nov 6, Apache-2.0. | The package exposes browser navigation, accessibility snapshots, actions and session options. Assertions and traces are distinct capabilities. A successful click does not verify the resulting state. [Playwright assertions](https://playwright.dev/docs/test-assertions) | `app-verifier/references/record-shape.md` already requires retrying readiness assertions, user-visible end states, console and network evidence. `fit-surface/scripts/collect-surface.mjs` ships a geometry probe for a supplied browser page. **Retain** the existing verification procedure and project-owned browser rig. |
| [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp/tree/0b37364dc0a88a804c6d73d3335e776adc7f33c4), Nov 6, Apache-2.0. | `src/tools/network.ts` exposes request listings and details. `src/tools/performance.ts` records traces and can fetch CrUX field data using trace URLs. The README documents separate usage statistics and update checks. | `web-app-design/references/rendered-checks.md` asks for performance evidence and `app-verifier` records failures. Neither ships reusable browser tracing. **Gap** for reproducible diagnostics when a project has no capture recipe. See the scoped follow-up below. |
| [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills/tree/1a2c79d4e6c4a2283dc2c614b6538cbe1ed5ca62), Oct 27. README declares MIT, with no separate license file at the pinned root. | React best practices ships a framework-specific rule set. The Web Design Guidelines skill fetches a [living rule file](https://github.com/vercel-labs/web-interface-guidelines/blob/main/command.md), whose current contents can differ from the pinned wrapper. A review rule set provides leads, with runtime acceptance still separate. | `review-source` and `deslop-ui` cover source and UI review with distinct evidence; the catalog does not ship the same React rule inventory. **Reject** a duplicated rule bundle and the claim that applying it proves production readiness. |
| [Webstudio](https://github.com/webstudio-is/webstudio/tree/44f0956579fc2a370aa2d9a4909e33474aa051e1), Nov 6, AGPL-3.0-or-later core. The optional animation package has a proprietary EULA. | A visual builder with CMS connections and independently hosted outputs. The CLI package declares the export entry point. The self-hosting docs distinguish dynamic export from static export, which drops features such as webhook forms and dynamic pages. [Export limits](https://docs.webstudio.is/university/self-hosting) | `web-app-design` generates a standalone variant review and guides source changes. It has no visual page editor, CMS binding or website export. **Reject** owning a second site-builder runtime in the catalog. |

## Claims checked independently

| Claim | Evidence and verdict | Local consequence |
| --- | --- | --- |
| AI web agents can beat most designers on speed, and one operator can replace a team. | **Unsupported.** An enterprise RCT of 96 Google engineers estimated about 21% less task time with a wide interval. METR found 19% longer completion times on experienced open-source developers' own tasks with early-2025 tools. Its late-2025 follow-up reported possible speedups but severe selection and timing limitations. Those studies vary in task, tools and population. None compares this stack with designers through accepted delivery. [Enterprise trial](https://arxiv.org/html/2410.12944v1), [METR follow-up](https://metr.org/blog/2026-02-24-uplift-update/) | **Reject** a speed, staffing or revenue claim in catalog guidance. |
| Generators and reusable components can produce a usable site quickly. | **Mixed.** Design2Code compared rendered implementations for 484 webpage screenshots, with human evaluation on a subset. It supports the feasibility of visual reconstruction in its setting. It does not establish full interaction, accessibility or maintainability. [Design2Code](https://aclanthology.org/2025.naacl-long.199/) | Preserve the current distinction between reference fidelity, integrated feature behavior and release evidence. |
| Browser automation and source guidelines make the result production-ready. | **Unsupported as a guarantee.** Playwright exposes assertions that can establish particular end states. W3C WAI says accessibility evaluation requires human judgment as well as tools. Chrome's Network guide documents diagnostic evidence, including initiators and sanitized HAR export. Sanitization removes specified headers and does not establish that remaining URLs or payloads are safe to share. [W3C WAI](https://www.w3.org/WAI/test-evaluate/), [Chrome Network reference](https://developer.chrome.com/docs/devtools/network/reference#export-requests-data) | Keep the current gates. Consider a trace handoff only after a concrete diagnostic need. |

## Change and follow-up

Updated `web-app-design/references/sites/19-21st-dev.md` to route legacy Magic
mentions to current 21st MCP documentation and explain the hosted boundary.
This prevents treating a local launcher as a local generation service and keeps
component search separate from generation access. It adds no dependency or new
workflow. During the November 14 recovery, the pinned proxy and current service
guide were checked again and the portable note was condensed. This report stays in
the private development catalog.

The browser tracing gap belongs to the project verification rig, with
`app-verifier` as the catalog's record owner. Revisit after a repeatable user
journey needs diagnostics that its current rig cannot capture. The smallest
trial would use an already authorized isolated test browser and a synthetic
fixture with a failed request or known slow interaction. Prove that the capture
locates the failure, preserves the visible feature assertion and produces a
reviewable artifact with approved data. Review file and URL contents before
sharing and account for the tool's optional external requests. No trace tool
was added.

## Validation and process

The following results are from the original November 6 candidate.

- PASS. `sh scripts/verify.sh` exited 0 with the catalog checker and bundled suites.
- PASS. `python3 scripts/check.py` on an extracted public tree with the portable
  edits reported 52 skills and zero errors.
- PASS. Final Markdown links to the development report resolve and
  `git diff --check` reports no whitespace errors.

NOT RUN for upstream installations and trials, app rendering or accessibility
acceptance, blind skill comparison, automatic selection, and publication. A
blind comparison would check whether an agent correctly identifies the hosted
boundary from a legacy Magic reference. It requires a separate authorized
evaluation. Recheck the 21st note when service setup, endpoint or entitlement
changes. Recheck the post's outcome claims only with evidence through accepted
delivery and comparable work.

The embed's shortened link was the quoted post, so following it alone would
have missed all seven repository URLs. The original browser body and
secondary link facets resolved the distinction. Vercel's pinned skill and its
live rules were tracked separately. The official source checks establish
capabilities and stated terms for the inspected paths only.
