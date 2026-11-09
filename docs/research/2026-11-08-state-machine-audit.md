# Implicit state machines and Pstack

November 8, 2026 (Pacific). Focused URL round on branch `greg/state-machine-audit`
from private main `31476093963069cc354c65e312014ab5af807d28`. The parent session chose
and integrated the changes. The primary catalog checkout and website checkout had unrelated
work. Trials used a read-only website snapshot of main at
`e0ed584f49a1fba56b81932893cea914622f4331` and a separate runtime scratch copy.

## Sources and coverage

| Source | What was checked | Rights |
| --- | --- | --- |
| [Lauren Tan's post](https://x.com/poteto/status/2119521036660314339), November 8 at 20:02 UTC | Direct reader returned 403 and exact-ID search found no author copy. The helper's sandbox could not resolve DNS. Its public network run retrieved the [official embed](https://publish.x.com/oembed?url=https%3A%2F%2Fx.com%2Fpoteto%2Fstatus%2F2119521036660314339&omit_script=1) and [secondary extraction](https://api.fxtwitter.com/2/status/2119521036660314339). The short bodies agree. No Article or attached media appeared. The helper retains PARTIAL; replies and the rendered X page were outside the recovered evidence. | Post rights unestablished |
| [Steve Ruiz's quoted post](https://x.com/steveruizok/status/2116552016218710389), October 31 | The second embed shortlink redirects here. The official embed agrees with the quoted extraction. It suggests finding implicit state machines and gives no test results. | Post rights unestablished |
| [Pstack](https://github.com/cursor/plugins/tree/6b0300214a09fd6029cfb7077043125758cd1fd2/pstack), v0.15.36 at November 6 commit | The first shortlink expands to the plugin. Read the formal creation and maintenance skills, statechart instructions, launcher, TLC execution, compilation entry points and rendering reference. The rest of the plugin is outside scope. | MIT, Lauren Tan. Original local prose, no vendored code or prompts |
| [W3C SCXML](https://www.w3.org/TR/scxml/), Recommendation, September 1, 2015 | Sections 3.4–3.5 and 3.13 define parallel states, guarded transitions and event ordering for SCXML. They do not prescribe a React or browser model. | Linked standard |
| [Newcombe et al.](https://lamport.azurewebsites.net/tla/formal-methods-amazon.pdf), September 29, 2014 | The authors found rare ordering failures by checking designs and used fault-injection and stress tests on implementation. This is evidence from distributed services. The paper separates logical correctness from emergent performance problems. | Linked author copy, reuse rights unestablished |
| [Bisharat et al.](https://arxiv.org/abs/2607.23425v1), July 26, 2026 | The abstract and introduction report that parsing, executable configuration and matching expected properties give different results. It evaluates generated specifications under its own benchmark. It does not test Pstack, the toolkit or the website. | Linked preprint, no material copied |

## Claims and dispositions

| Candidate | Upstream mechanism and evidence | Local result |
| --- | --- | --- |
| Find hidden lifecycle state and check one material property | Pstack's creation skill maps a property to code, chooses a checker, and requires a failing probe and replay. AWS reports practical value on concurrent designs. The post offers a workflow and makes no measured effectiveness claim. | **Adopt.** `state-machine-audit` owns discovery, the transition ledger, scoped evidence and replay. `to-spec` can preserve a useful model in a spec. `app-verifier` owns launch and smoke-check recipes. Neither supplies a state audit. |
| Explain a flow with a small statechart | Pstack projects TLC states through a view module. W3C provides precise semantics for parallel states and guarded transitions. A chart can omit distinctions that matter to a failing path. | **Retain.** Mermaid remains the small Markdown format already used by `diagram-design`. The new audit supplies the ledger and evidence. Generic diagram work and interactive node maps remain with their existing owner. |
| Generate diagrams and shortest failure paths from a model check | Pstack's `scripts/statechart` runs TLC and emits a report, diagnostic output and Mermaid where the graph fits its limits. The default setup may install Java and TLC through mise. A supplied view executes as code. The optional renderer uses a separate package. Source inspected. | **Gap.** The new skill can use the project's checker and hand off Mermaid. It ships no model-to-chart compiler. If a project adopts TLA+, trial the pinned tool against a finite synthetic pass and failure. Require a reproducible command, matching trace and guard labels, and distinct results for failed properties and tool errors before adopting machinery. |
| Generate a permanent verifier skill per subsystem by default | Pstack supplies creation and maintenance guidance for project-local verification. The source does not establish that every subsystem benefits from this upkeep. Bisharat et al. give a reason to check model fidelity separately from checker success. | **Reject** as a default. Keep audit outputs in scratch unless authorized to retain them. If a project already owns a model, use its last verified revision and covered paths to check for drift. |

The smallest useful catalog addition is one distinct audit entry. It uses local source,
the nearest test seam and Mermaid. The release ships the reusable procedure. The source
review and website findings stay in this private research index.

## Website trials

The v1 listening-room trial and a no-skill control ran in separate fresh Codex contexts.
Both read the same pinned source and got the same task. Their probes addressed different
properties. The parent ran the two closest existing Vitest suites against the pinned code
and an isolated copy of dependencies from a worktree with the identical lockfile. Node
26.13.0 and Vitest 5.0.5 ran 19 tests across both suites, all passing. The main checkout's
dependencies lacked Vitest, so they were unsuitable for the trial.

- **Playback completion guard, confirmed by a negative control.** Start playback on A with
  a deferred promise, start B, then reject A's promise with `NotSupportedError`.
  `MelePlayer.tsx` captures the request at `play`, invalidates it when the track effect
  loads B, and drops the old rejection in `onPlayError`. In scratch, removing just the
  request comparison made the existing late-failure test show the failure notice on B
  (exit 1). Restoring the file returned exit 0. Run from `apps/portfolio`:
  `npm test -- src/components/mele/MelePlayer.test.tsx -t 'ignores a late failure'`.
- **Search notice, reproduced in happy-dom.** Mock the clipboard with a deferred promise.
  Open search, choose Copy email address, close, reopen, and resolve the first promise.
  The fresh search's `role="status"` was empty before resolution and then showed the old
  action's success text. The assertion that it stays empty failed (exit 1). The actual
  `SearchButton` and `SearchDialog` ran under MemoryRouter. Clipboard and synchronous
  dialog open/close were controlled. In `SearchDialog.tsx`, the open effect clears notice
  (lines 118–128), the action completion writes notice without a session check (153–162),
  and the status element prefers notice over the current result announcement (251–254).
  This proves the tested DOM output. Screen-reader speech and native browser timing are
  separate checks.

```mermaid
stateDiagram-v2
    [*] --> FirstSearch: open
    FirstSearch --> CopyPending: choose Copy email address
    CopyPending --> ClosedPending: close while clipboard is pending
    ClosedPending --> NewSearch: reopen and clear notice
    NewSearch --> StaleNotice: old clipboard completion updates status
```

This slice omits search ranking, focus, native close timing, navigation and other actions.
The proposed invariant is that a reopened search should display announcements for its own session.

The v1 guided player run found a separate retry issue. After the first metadata event
applied the shared link's 42-second seek, a simulated native media error followed by
Play loaded the same source and left the element at zero. The same case passed when
the error arrived before the first metadata event. An offline Chromium primitive
confirmed that reloading a healthy local WAV clears the current time. The component
replay used React and controlled the error and event order. The site uses Preact. It does not establish that a recoverable
post-metadata error follows that sequence in each browser. Preserving position on
retry is a proposed expectation. See `MelePlayer.tsx` at lines 93–103 and 433–452.

The player control reproduced a same-track pause and rewind after Back from an
in-page anchor. In MemoryRouter, leaving the entry saved 37 seconds, playback
continued to 52, and Back restored 37 with playback paused. The existing spec
describes history navigation as opening paused, but does not resolve fragment-only
moves on a mounted player. Treat this as an observed behavior with a policy question.
The search control's extracted-callback probe found a cold lazy-load ordering
where Back can precede dialog mount, so the mounted dialog takes the destination as
its starting location. The actual lazy chunk and native browser timing were not replayed.

The refined skill's fresh search run tested a different completion owner, the browser.
It mounted the pinned search components in a local React and MemoryRouter fixture in
Chromium 156. Synthetic clicks and keyboard events controlled the ordering. After X closed
the dialog, a shortcut reopened it before a frame. The earlier native close event then
cleared the parent's open state and closed the new opening. Waiting for close before
reopening worked. The original failed (exit 2), a scratch guard forwarding close only
when the dialog was currently closed passed (exit 0), and restored source failed again.
The fixture used locally available React, Vite and React Router, and stubbed the search
index. It used the real native dialog methods and close event. It does not measure
frequency, focus, other browsers or the shipped Preact site's behavior.

A fresh run with the refined skill also revisited the player. It used a source-derived
Node probe to check the load effect when Back restores an entry for the same source.
A saved zero equal to the other entry's starting value caused the effect to skip, leaving
the modeled 37-second position. A different saved start and a scratch entry-dependency
variant both triggered the effect. This is source-level evidence and leaves the browser
replay open.

The runs used fresh Codex contexts at the session's default model and effort. Each arm got
the same task for its surface and the same site source. The guided arms read the skill by
path. The prompts asked for one risky invariant, a reproducible check and a small Mermaid
statechart. The separate judge checked owner and source accuracy, invariant, event and guard
coverage, evidence and limits, chart fidelity, and scope. The refined procedure was tested
on both surfaces. The last source-credit edit did not change its steps.

The independent v1 artifact review passed all six criteria for the player control.
The guided result passed five. Its chart partially met fidelity because it merged a
native media error and a play-promise rejection, which can have different retry
guards. Its ledger kept them distinct. The judge gave an empty result zero passes.
In the refined search comparison, the guided result met all six criteria. The search
control partially met the invariant criterion because it presented cancellation of
an unresolved open request as an existing promise. The source promises dismissal
only after the dialog has opened. The final player source probe was a fresh execution
and did not receive a separate rubric grade. The paired runs used different probes
and harnesses and do not establish a general improvement over no-skill runs.

The scratch trials prompted two refinements. The ledger now traces a completion's ownership
across close and reopen, including when both sessions look identical. The check now names
stubbed platform behavior and confirms the expected assertion fails before restoring the
guard. The site experiments stayed in scratch.

## Process and remaining checks

The official embed included a shortlink to the quote that the secondary body's link list
omitted. Checking both ledgers avoided dropping the quoted source. Reading the Pstack launcher
and execution path also exposed a dependency-install path that a feature summary would miss.
The existing source-recovery and capability-comparison guides already cover these steps.

Automatic skill selection, installed state, full-site browser replay and Pstack runtime
were outside these trials. Recheck models when their covered code changes,
and verify native timing in a real browser before treating a mocked sequence as browser evidence.
