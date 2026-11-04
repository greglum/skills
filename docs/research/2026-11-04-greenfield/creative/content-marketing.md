# content-marketing

Decision: **refine**. Priority P2; confidence medium.

**Current owner and value.** The offline campaign builder validates claim-linked input, writes briefs/tagged URLs and compares matching observation cohorts. It is genuine repeatable machinery, but source truth, URL availability and causal marketing effect remain manual checks. Local evidence: `skills/content-marketing/SKILL.md:9`; `skills/content-marketing/SKILL.md:75`; `skills/content-marketing/scripts/performance.py:24`.

**Alternatives.** [Marketing Skills content strategy](https://github.com/coreyhaines31/marketingskills/blob/88c79f6528a9347420e57ceb1fff9a60de651768/skills/content-strategy/SKILL.md) (coreyhaines31): Broader topic/product/content portfolio planning, with customer research and distribution routing. Static source inspection only; no local runtime or comparative quality trial. [RampStack content distribution](https://github.com/rampstackco/claude-skills/blob/9b90db257f7395fab76ff9bfcb808456709f6af3/skills/content-distribution/SKILL.md) (rampstackco): Separate audience-channel fit and owned/earned/paid distribution discipline. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Start with a campaign decision and evidence package, then distinguish a planning-only invocation from a review of actual exported results. Keep the existing strict builder and output contract. Route optional portfolio/topic research to a conditional reference, and have channel briefs consume checked claims rather than ask a marketing strategist to invent product narrative.

**Why and what could change the decision.** The source-backed private campaign package is more concrete than generic content advice and should survive. The current title spans choosing topics, channels, package production and measured review. Sharper mode routing would reduce reading while retaining one coherent campaign lifecycle. A source review alone does not justify importing a full growth-marketing library. Planning and review use the same claim IDs, URLs and experiment record. Splitting them into standalone skills could create duplicate ledgers and make provenance worse.

**Preserve and test.** Strict schema and exclusive output creation; No account, analytics or publishing setup; Matched metric/account/age-window definitions; Private data remains outside commits. Acceptance: Plan-only task finishes with usable claim-linked brief; Review task preserves partial/unavailable observations; Compare decisions with and without the skill using held-out exports.

**Next move.** Prototype two conditional routes in a draft, then compare completion and omission errors before adopting. No relevant pending refinement established.

[Source ledger and coverage](../creative.md#primary-source-ledger).
