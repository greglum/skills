# Hardening fixes: content-marketing

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.719` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/content-marketing/SKILL.md:3`): Description says 'campaign links' without common 'UTM' phrasing and omits exclusions for peer/competitor research and thumbnail/clip creation.
- Fix: Tighten description to include 'UTM links' and exclude peer research (social-research), thumbnails (thumbnail-production), and clip repurposing (repurpose-long-video).

### M02_sibling_boundaries: 3.0
- Deduct -1.0 (`skills/content-marketing/SKILL.md:70`): Overlap pair P036 (content-marketing vs distribution-draft, auto-explicit, S is auto): disambiguation is in body only, not frontmatter description.
- Deduct -0.5 (`skills/content-marketing/SKILL.md:3`): Overlap pair P037 (content-marketing vs motion-film, auto-auto): only content-marketing description excludes film production; motion-film omits the boundary.
- Deduct -2.0 (`skills/content-marketing/SKILL.md:3`): Overlap pair P038 (content-marketing vs repurpose-long-video, auto-auto): boundary exists only in repurpose-long-video body, not in either description.
- Deduct -1.5 (`skills/content-marketing/SKILL.md:3`): Overlap pair P039 (content-marketing vs social-research, auto-auto): only social-research description disambiguates; content-marketing omits it.
- Deduct -2.0 (`skills/content-marketing/SKILL.md:61`): Overlap pair P040 (content-marketing vs thumbnail-production, auto-auto): boundary exists only in content-marketing body (line 61), not in descriptions.
- Fix: Add compact sibling exclusions to content-marketing's description (for social-research, thumbnail-production, repurpose-long-video, and distribution-draft) and coordinate mutual exclusions in sibling descriptions.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/content-marketing/SKILL.md:32`): Step 1 includes an 8-line outside-trend intake sub-workflow that stays outside the JSON schema and overlaps with social-research.
- Fix: Move outside-trend intake notes to a short handoff note accepting dated evidence from social-research or an optional reference section.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/content-marketing/SKILL.md:122`): Link to references/sources.md at end of step 4 has no conditional trigger telling the agent to read it only when reviewing provenance or adapting the workflow.
- Fix: Prefix the link with a conditional trigger such as 'Read references/sources.md only when checking provenance or adapting the workflow.'

### M07_procedure: 9.5
- Deduct -0.5 (`skills/content-marketing/SKILL.md:74`): Steps 1 and 2 ask to store trend notes and multi-item release order outside the JSON schema in an unspecified 'private source note' or 'private brief' without naming a file or structure.
- Fix: Name the optional companion markdown note (for example release-notes.md alongside campaign-input.json) and its minimal fields.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/content-marketing/SKILL.md:90`): Step 3 runs campaign.py and inspects outputs but does not explicitly require reporting the script command and exit code receipt in the final delivery.
- Fix: Require reporting the campaign.py command, exit code, output directory path, and blocked-item count in the step 3 finish summary.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/content-marketing/scripts/test_campaign.py:68`): scripts/test_campaign.py does not exercise the Shorts related_video watch-URL blocker (campaign.py:123) or sensitive query-parameter rejection (campaign.py:54).
- Fix: Add planted-defect subtests in test_campaign.py for invalid related_video URLs and sensitive query parameters (token, email, api_key).

### M13_consistency_composition: 7.5
- Deduct -1.5 (`skills/content-marketing/SKILL.md:61`): Step 2 directs 'use thumbnail-production' without declaring thumbnail-production in packs.json companions or providing an absent-companion fallback.
- Deduct -1.0 (`skills/content-marketing/SKILL.md:32`): One-sided handoff with social-research: docs/workflows.md:50 and social-research route into content-marketing, but content-marketing does not name social-research or the handoff input it accepts.
- Fix: Add an absent-companion fallback at line 61 (or declare companions in packs.json if required) and document the accepted dated-evidence handoff from social-research in step 1.

### M15_freshness_provenance: 9.5
- Deduct -0.5 (`skills/content-marketing/SKILL.md:81`): SKILL.md hardcodes a living YouTube Shorts description-link constraint without tying it to the dated check in references/platforms.md.
- Fix: Point step 2 to references/platforms.md for living YouTube Shorts link rules instead of stating the constraint as timeless in SKILL.md.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace at the current revision in docs/verification.md.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script tests pass, but no paired with-vs-without-skill behavioral run graded by an independent judge exists at the current revision.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger trace on target harnesses and an independently judged paired behavioral trial, then record results in docs/verification.md.
