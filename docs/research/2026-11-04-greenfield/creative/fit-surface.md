# fit-surface

Decision: **keep**. Priority P1; confidence high.

**Current owner and value.** The bundle has an actual browser-evaluated, nonmutating geometry collector and a browser fixture checker. It records scroll/clipping/viewport/target observations and partial light-DOM coverage, but does not establish semantics, contrast, closed-shadow coverage or accessibility conformance. Local evidence: `skills/fit-surface/SKILL.md:20`; `skills/fit-surface/SKILL.md:39`; `skills/fit-surface/scripts/collect-surface.mjs:1`.

**Alternatives.** [Impeccable adapt/detector](https://github.com/pbakaus/impeccable/blob/5af4319c4e7a7ee3e5e2b9fe899bcfb21c6190cb/skill/reference/adapt.md) (pbakaus): Context-specific adaptation guidance and browser detection; broader than container/height-budget measurement. Static source inspection only; no local runtime or comparative quality trial. [RampStack accessibility audit](https://github.com/rampstackco/claude-skills/blob/9b90db257f7395fab76ff9bfcb808456709f6af3/skills/accessibility-audit/SKILL.md) (rampstackco): A broader WCAG audit/report process. It is procedural rather than a substitute for our measured fit collector. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Keep a narrow responsive-fit owner driven by a matrix of usable boxes, chrome, themes and difficult data. Reuse the collector as a measurement primitive and keep the project rig responsible for state navigation. Produce evidence and one owning-layer repair, not a generic mobile redesign. Height/zoom and intentional scrolling remain meaningful contracts, not automatic errors.

**Why and what could change the decision.** This is one of the clearest useful local specializations. Neither a generic accessibility checklist nor an aesthetic adapter provides the same reproducible floor/container evidence. Preserve its implemented collector and honest partial coverage. The merged baseline blanket fixed-height suggestion does need correction, but that correction is already pending and should be reconciled rather than duplicated. A detector like Impeccable can collect more classes of UI evidence and may eventually subsume this tool. Replacing the owner is justified only after equivalent container/chrome/state coverage and nonmutation are demonstrated on actual fixtures.

**Preserve and test.** Existing design system; No real data mutations; Measured boxes and every omitted cell; Intentional scroll and reachable hidden facts. Acceptance: Chrome-narrowed wide viewport and nested dialog cases; Short viewport and supported zoom preserve controls; Collector reports partial coverage rather than false pass.

**Next move.** Keep the owner and collector; integrate the existing pending height-budget refinement, then run targeted fit trials. Pending checkout changes fixed-height panels into design-owned min/max/fixed sizing and adds short-viewport/zoom reachability checks.

[Source ledger and coverage](../creative.md#primary-source-ledger).
