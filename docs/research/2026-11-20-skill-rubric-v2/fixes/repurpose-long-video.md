# Hardening fixes: repurpose-long-video

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.656` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.0
- Deduct -1.5 (`skills/repurpose-long-video/SKILL.md:3`): Automatic skill description lacks an explicit 'when NOT to use' boundary (post-copy and campaign exclusions are buried at body lines 139-140).
- Deduct -0.5 (`skills/repurpose-long-video/SKILL.md:3`): Minor synonym gap: omits common user phrasing such as Shorts, Reels, or podcast/talk highlights.
- Fix: Add common short-form terms (Shorts/Reels/highlights) and explicit negative boundaries (not thumbnails, social copy, or campaigns) within the 360-character budget.

### M02_sibling_boundaries: 3.5
- Deduct -2.0 (`skills/repurpose-long-video/SKILL.md:140`): Overlap pair P038 (content-marketing vs repurpose-long-video, auto-auto): tie-breaker appears only in repurpose-long-video body line 140, not in descriptions.
- Deduct -1.0 (`skills/repurpose-long-video/SKILL.md:139`): Overlap pair P060 (distribution-draft vs repurpose-long-video, auto-explicit, S is auto): tie-breaker appears only in repurpose-long-video body line 139, not in descriptions.
- Deduct -0.5 (`skills/repurpose-long-video/SKILL.md:3`): Overlap pair P103 (motion-film vs repurpose-long-video, auto-auto): only repurpose-long-video mentions motion-film in description; motion-film omits repurpose-long-video.
- Deduct -3.0 (`skills/repurpose-long-video/SKILL.md:3`): Overlap pair P113 (repurpose-long-video vs thumbnail-production, auto-auto): neither description nor body distinguishes them.
- Fix: Add explicit description exclusions for thumbnail-production, content-marketing, and distribution-draft, and coordinate reciprocal description exclusions in those siblings and motion-film.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/repurpose-long-video/references/sources.md:47`): Minor repetition: references/sources.md lines 47-55 duplicate the Clipify provenance note already in references/clip-export.md lines 92-101.
- Fix: Keep the Clipify provenance note in one owner (references/sources.md) and replace the duplicate section in references/clip-export.md with a short pointer.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/repurpose-long-video/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml has no policy.allow_implicit_invocation value.
- Fix: Add policy.allow_implicit_invocation: true to agents/openai.yaml.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/repurpose-long-video/scripts/export_clips.py:159`): Minor edge gap: scripts/export_clips.py parses sample_aspect_ratio directly with Fraction (breaking on ffprobe 'N/A' or '0:1' values) and its failure.json handler omits KeyError/TypeError.
- Fix: Default 'N/A'/'0:1' SAR to 1:1 (or fail cleanly with an explicit SAR error) and catch KeyError/TypeError when writing failure.json in scripts/export_clips.py.

### M13_consistency_composition: 7.5
- Deduct -1.5 (`packs.json:91`): Undeclared companion: SKILL.md line 36 names motion-film as a companion skill required for final caption/export acceptance, but packs.json omits repurpose-long-video from companions.
- Deduct -1.0 (`skills/repurpose-long-video/SKILL.md:139`): One-sided handoffs: SKILL.md lines 122 and 139-140 hand off to motion-film, distribution-draft, and content-marketing without matching accepted-input contracts in those receivers.
- Fix: Add "repurpose-long-video": ["motion-film"] to packs.json companions and document matching handoff contracts (edit-list path, source identity, unverified checks) on both sides.

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/repurpose-long-video/SKILL.md:140`): Product/platform rule ('links in a Shorts description are not a clickable traffic route') is hardcoded in SKILL.md without an observation date or recheck trigger.
- Fix: Move the YouTube Shorts clickable-link rule to a dated note with a recheck trigger (or keep SKILL.md focused on checking current destination rules).

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or should-not-trigger traces at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled test_select_clips.py and test_export_clips.py suites pass (covering synthetic NTSC/VFR checks noted in docs/verification.md:95-96), but there is no paired with-vs-without-skill evaluation graded by an independent judge at the current revision.
- Fix: Run and record fresh trigger traces across target harnesses and an independently judged paired with-vs-without-skill clip selection and export evaluation.
