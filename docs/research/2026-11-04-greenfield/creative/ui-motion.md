# ui-motion

Decision: **keep**. Priority P1; confidence high.

**Current owner and value.** A state/lifecycle/performance diagnostic workflow with rendered-review and visual-editor branches. It supplies no generic performance recorder. The local performance reference already insists on a reproduced trace, treats compositor use as conditional and preserves real state when pausing invisible effects. Local evidence: `skills/ui-motion/SKILL.md:20`; `skills/ui-motion/SKILL.md:37`; `skills/ui-motion/references/performance.md:8`.

**Alternatives.** [Emil animation performance](https://github.com/emilkowalski/skills/blob/c8a79627b59d72d764d6ab6f2c87c09a48169833/skills/animation-performance/SKILL.md) (emilkowalski): Dedicated frame-budget and driver/property diagnosis; some static claims remain browser/version dependent. Static source inspection only; no local runtime or comparative quality trial. [Impeccable optimize](https://github.com/pbakaus/impeccable/blob/5af4319c4e7a7ee3e5e2b9fe899bcfb21c6190cb/skill/reference/optimize.md) (pbakaus): Measures overall UI load/runtime/network bottlenecks and before/after impact; broader than an interrupted motion lifecycle. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Keep one diagnostic owner for broken state transitions and stutter. Input is an observed interaction, state owner, runtime version and reproducible measurement. Output is a causal explanation, responsible-layer repair and the same-action after evidence. Load cost diagnosis only for measured performance symptoms, while always checking lifecycle cleanup for continuous effects. Use the consuming app recorder instead of inventing a universal profiler.

**Why and what could change the decision.** This owner earns its place beyond a motion builder because the hard problem is state handoff, cancellation and resource lifetime. The current conditional performance branch is already more careful than generic compositor/property advice. Splitting out a second animation-performance skill would increase selection overlap until a substantial independent tool or separately requested workflow exists. The combined diagnostic scope is broad enough that performance-only users may not find the right branch. Better trigger examples or one conditional router could help, but no observed selection failure was measured here.

**Preserve and test.** Real pending/settled/error state; Existing primitive focus and lifecycle; Measured same-action comparison; No blanket property swaps or unverified smoothness. Acceptance: Rapid close/reopen cannot accept stale completion; Hidden visual work pauses while underlying operation finishes; Trace identifies the bottleneck and after measurement uses the same load.

**Next move.** Keep; use a held-out state-handoff and load-stutter case to test branch selection and diagnostic value. No relevant pending refinement established.

[Source ledger and coverage](../creative.md#primary-source-ledger).
