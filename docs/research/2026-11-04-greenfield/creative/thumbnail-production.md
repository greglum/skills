# thumbnail-production

Decision: **keep**. Priority P2; confidence high.

**Current owner and value.** A production/rights/brief/export workflow, with image creation delegated to available tools. It does not ship a provider adapter or compositor. Current merged source has explicit multi-reference contribution checks and separates observed thumbnail design from unproven growth. Local evidence: `skills/thumbnail-production/SKILL.md:15`; `skills/thumbnail-production/SKILL.md:41`; `skills/thumbnail-production/SKILL.md:64`.

**Alternatives.** [YouTube thumbnail brief](https://github.com/sergebulaev/youtube-skills/blob/73cd16a05b589d755bf2eef3e4ee9db9e2df5494/skills/yt-thumbnail-brief/SKILL.md) (sergebulaev): Produces focal subject/short text/concept briefs and a publishing handoff; explicitly does not generate images. Static source inspection only; no local runtime or comparative quality trial. [Media Production image generator](https://github.com/salomonMuriel/media-production-skills/blob/6ba42845c9d355776fb10091e47ee32e035509fc/skills/image-generation/scripts/gen_image.py) (salomonmuriel): Has generation/edit command routing, variant/contact-sheet interfaces and provenance-sidecar plumbing; provider/model facts and commercial calls were not tested. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Keep one image-delivery owner for a truthful promise, cleared assets, editable composition and platform exports. Use the host image/composition capability rather than bundle another provider by default. Separate a private review export from account-specific publish-readiness; retain variant comparison only when requested. A reusable face bank or remote photo transfer is a separate approved input, not a setup prerequisite.

**Why and what could change the decision.** The outcome is independently useful and already avoids confusing a concept brief with an actual exported image. External providers add tooling, but the host already has image tools and no repeated need for a catalog-owned API is established. The pending narrow export-authority refinement is useful and should be reconciled, while preserving recently merged multi-reference checks. Without bundled compositing or metadata inspection it depends heavily on the chosen environment. If repeated production reveals that exact type/face composites or provenance stripping are unreliable, a small deterministic local helper may add more value than another prose rule.

**Preserve and test.** Truthful video promise and optional faces; Separate photo-use and transfer authority; Editable source and checked real file properties; No upload or growth claim from source review. Acceptance: Produce a private review image with account controls unavailable; Preserve reference roles and real identity in cleared inputs; Inspect each actual platform crop/format without claiming native upload proof.

**Next move.** Keep; integrate the existing narrow private-export refinement and evaluate a deterministic helper only after a repeated failure. Pending installed-root diff against its own older HEAD changes only private-export versus publish-ready account checks. Its full-file difference from merged main is BASE DRIFT, not deletion of Scenario checks.

[Source ledger and coverage](../creative.md#primary-source-ledger).
