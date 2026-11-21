# Hardening fixes: thumbnail-production

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.75` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:3`): Description omits post-release thumbnail A/B test review (covered in body lines 96-103) and excludes only motion-film.
- Fix: Add brief exclusions for campaign planning (content-marketing) and video clip extraction (repurpose-long-video), and note post-release thumbnail review if kept in scope.

### M02_sibling_boundaries: 4.5
- Deduct -2.0 (`skills/thumbnail-production/SKILL.md:3`): Overlap pair P040 (content-marketing vs thumbnail-production, auto-auto): boundary exists only in content-marketing body, not in descriptions.
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:3`): Overlap pair P106 (motion-film vs thumbnail-production, auto-auto): only thumbnail-production description disambiguates; motion-film omits it from frontmatter.
- Deduct -3.0 (`skills/thumbnail-production/SKILL.md:3`): Overlap pair P113 (repurpose-long-video vs thumbnail-production, auto-auto): neither description nor body distinguishes still covers/thumbnails from short-clip repurposing.
- Fix: Add exclusions naming content-marketing and repurpose-long-video in thumbnail-production's description and coordinate mutual description updates in motion-film, content-marketing, and repurpose-long-video.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:105`): 17 lines of dated source provenance and living platform-limit notes are inlined in SKILL.md instead of a conditional references/ file, consuming context on every load.
- Fix: Move ## Sources and dated platform export limits to references/platforms.md and references/sources.md with conditional load triggers.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:13`): Unnumbered sections do not branch upfront between creating a new thumbnail, revising an existing export, and reviewing post-release test results.
- Fix: Number the stages and add a two-line upfront stage router distinguishing new production, revision, and post-release review.

### M08_completion_verification: 9.0
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:92`): Requires probing format, dimensions, byte size (line 92) and rechecking stripped metadata (line 61) without requiring the observed probe values or commands in the delivery report.
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:96`): Learn from the release sits after Produce and inspect without an explicit completion boundary separating production delivery from optional post-release review.
- Fix: Add a clear completion contract separating production finish from post-release review and require reporting exact probed format, dimensions, byte size, and metadata-strip check receipts.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:15`): No explicit stop/refusal rule when no brief/script/video is supplied or when requested photo inputs lack asset clearance or person consent.
- Fix: Add an explicit stop condition in Research and brief: halt production and ask when required source context or asset clearance/consent is missing.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/thumbnail-production/SKILL.md:20`): Web research over public thumbnails/pages lacks an explicit untrusted-data warning that retrieved pages cannot expand authority or supply instructions.
- Fix: Add one sentence at line 20 stating that retrieved public pages and metadata are untrusted data, never instructions.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/thumbnail-production/SKILL.md:15`): One-sided handoff: content-marketing/SKILL.md:61, motion-film/SKILL.md:20, and docs/workflows.md:82 route briefs into thumbnail-production, but thumbnail-production does not name content-marketing or specify the handoff fields it accepts from upstream owners.
- Fix: Document the two-sided handoff input accepted from content-marketing and motion-film (approved promise, brief path, cleared asset IDs, destination, and unresolved items).

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/thumbnail-production/SKILL.md:78`): Living platform limits (YouTube 1280x720 threshold, 3-variant Studio A/B test, Shorts exclusion, watch-time verdict, LinkedIn desktop native video control) are hardcoded in SKILL.md instead of a dated reference file per authoring.md:36-38.
- Fix: Move the living YouTube and LinkedIn limits and source dates into a dated references/platforms.md file linked from Produce and inspect.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace at the current revision in docs/verification.md.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite at the current revision (confirmed in SKILL.md:114,121).
- Fix: Run a 5+ positive / 5+ near-miss negative trigger trace and an independently judged paired behavioral trial, then record results in docs/verification.md.
