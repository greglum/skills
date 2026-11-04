# review-animations

Decision: **keep**. Priority P2; confidence high.

**Current owner and value.** A read-only domain audit with severity, source locations and separate rendered leads. It has no runtime profiler. Project motion decisions outrank defaults, and unresolved visual hypotheses do not become confirmed code findings. Local evidence: `skills/review-animations/SKILL.md:18`; `skills/review-animations/SKILL.md:36`; `skills/review-animations/SKILL.md:69`.

**Alternatives.** [Emil strict animation review](https://github.com/emilkowalski/skills/blob/c8a79627b59d72d764d6ab6f2c87c09a48169833/skills/review-animations/SKILL.md) (emilkowalski): Detailed taste/performance standards and aggressive triggers, including several broader property and keyboard restrictions than our local owner. Static source inspection only; no local runtime or comparative quality trial. [Impeccable motion review criteria](https://github.com/pbakaus/impeccable/blob/5af4319c4e7a7ee3e5e2b9fe899bcfb21c6190cb/skill/reference/animate.md) (pbakaus): Motion purpose, mode-specific focal treatment, interruption, target-device and reduced-motion checks within a wider design workflow. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Keep an independent motion-review contract whose input is an exact diff/surface and product policy, and whose output distinguishes confirmed blockers, repair suggestions and unresolved device/feel leads. Keep taste defaults advisory when the design owner chose otherwise. Share artifact identity and measurements with the builder; do not let the builder self-approve a subjective animation.

**Why and what could change the decision.** A distinct audit preserves authority and makes independent checking easier. Our local procedure already avoids several overbroad upstream assumptions, such as a universal prohibition on necessary layout animation. A newer external standard is therefore a comparison input, not an automatic upgrade. Review value should be tested through missed defects and false positives, not number of flags. A separate named audit can add overhead for tiny CSS edits and duplicate a competent builder. A smaller embedded checklist may suffice when no independent reviewer is required, provided self-review is labeled honestly.

**Preserve and test.** Read-only source review; Repository policy outranks defaults; Rendered risks remain leads until observed; No arbitrary overall quality score. Acceptance: Seed interruptibility/focus regressions and deliberate approved exceptions; Independent judge measures both misses and false positives; Source-only audit never claims smooth playback.

**Next move.** Keep; calibrate severe taste triggers against approved motion and actual regression fixtures before editing the rubric. No relevant pending refinement established.

[Source ledger and coverage](../creative.md#primary-source-ledger).
