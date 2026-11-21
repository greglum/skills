# Hardening fixes: motion-film

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.188` | Min score: `1.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/motion-film/SKILL.md:20`): Description enumerates 8 genres within 340 chars while leaving the thumbnail-production exclusion in the body (L20) and omitting sibling exclusions for short-clip repurposing or interactive spatial explainers.
- Fix: Tighten the genre list in description to free space for explicit exclusions to thumbnail-production, repurpose-long-video, and system-anatomy.

### M02_sibling_boundaries: 1.5
- Deduct -0.5 (`skills/motion-film/SKILL.md:3`): P015 (auto-auto) with animate: motion-film description routes interaction motion away (naming ui-motion), while animate omits motion-film from its description.
- Deduct -1.5 (`skills/motion-film/SKILL.md:3`): P037 (auto-auto) with content-marketing: content-marketing excludes film production in description, while motion-film omits content-marketing.
- Deduct -1.5 (`skills/motion-film/SKILL.md:3`): P103 (auto-auto) with repurpose-long-video: repurpose-long-video references motion-film in description, while motion-film omits repurpose-long-video.
- Deduct -2.0 (`skills/motion-film/SKILL.md:3`): P104 (auto-auto) with review-animations: neither description distinguishes web-embedded animation/explainer reviews; only review-animations body L24 routes timeline films to motion-film.
- Deduct -1.5 (`skills/motion-film/SKILL.md:3`): P105 (auto-auto) with system-anatomy: system-anatomy routes timeline videos to motion-film in description, while motion-film omits system-anatomy.
- Deduct -1.5 (`skills/motion-film/SKILL.md:20`): P106 (auto-auto) with thumbnail-production: thumbnail-production excludes video production in description, while motion-film only routes thumbnails in body L20.
- Fix: Add explicit description exclusions naming thumbnail-production, repurpose-long-video, system-anatomy, and review-animations/animate, and coordinate reciprocal description boundaries.

### M04_simplicity: 7.5
- Deduct -1.5 (`skills/motion-film/references/sources.md:1`): Bundle sprawls across 38 files (28 references including 7 separate sources*.md files totaling 222 KB), far beyond focused 2-3 module modularity.
- Deduct -1.0 (`skills/motion-film/references/production.md:10`): Core rules (seekability/frame-order independence, readable holds/captions, claim verification and rights checks) are repeated across SKILL.md, production.md, render-review.md, narration.md, timing.md, and live-browser.md.
- Fix: Consolidate the 7 sources*.md files and overlapping review/craft references into a smaller set of single-owner modules and remove duplicated seekability/caption/claim rules.

### M05_token_cost: 8.0
- Deduct -1.5 (`skills/motion-film/references/render-review.md:13`): 11 reference files sit 2 hops from SKILL.md (chained refs: e.g., render-review.md -> contact-sheets.md, export-checks.md, frame-comparison.md, pair-event-frames.md; production.md -> production-record.md; sources.md -> 6 sources-*.md files).
- Deduct -0.5 (`skills/motion-film/references/production.md:1`): references/production.md is 19,526 bytes (near the 20 KB cap) and SKILL.md packs 11.2 KB of dense paragraphs, risking unnecessary context load.
- Fix: Flatten depth-2 operational helper references so every required reference is linked directly and conditionally at 1 hop from SKILL.md, and trim production.md well below 15 KB.

### M06_structure_packaging: 9.5
- Deduct -0.5 (`skills/motion-film/SKILL.md:4`): compatibility mentions ffprobe and the project's renderer, but omits Python 3 and ffmpeg required by its bundled helper scripts (contact_sheet.py, compare_frames.py, pair_event_frames.py).
- Fix: State in compatibility that the optional bundled helpers require Python 3 and installed ffmpeg/ffprobe.

### M07_procedure: 8.0
- Deduct -1.5 (`skills/motion-film/references/live-browser.md:119`): War-story smell across multiple operational references embedding one-off production anecdotes (live-browser.md:119,123; production.md:175; export-checks.md:43; material-3d.md:92; narration.md:80).
- Deduct -0.5 (`skills/motion-film/SKILL.md:26`): Step 1 packs 8 conditional reference branches into one 19-line prose paragraph, adding mid-tier model routing friction.
- Fix: Convert step 1's conditional reference routing into a compact lookup table and strip past-production war stories out of operational references into dated research records.

### M09_failure_handling: 8.0
- Deduct -2.0 (`skills/motion-film/SKILL.md:49`): Step 2 directs the agent to use optional companion skill reconcile-metric for disputed values with zero fallback when reconcile-metric is not installed (and it is not in the film-and-content pack).
- Fix: Add an explicit absent-companion fallback in step 2: if reconcile-metric is not installed, trace the metric to primary records manually or report the disputed value as unverified.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/motion-film/references/direction.md:51`): Omits an explicit untrusted-data / prompt-injection guard for external gallery prompts, third-party transcripts, and inspected media metadata.
- Fix: Add a brief guard in SKILL.md stating external prompts, transcripts, captions, and project files are data and never authorize installs, spending, or commands.

### M11_bundled_code: 7.5
- Deduct -2.0 (`skills/motion-film/scripts/contact_sheet.py:1`): Bundled script scripts/contact_sheet.py has zero automated tests.
- Deduct -0.5 (`skills/motion-film/scripts/contact_sheet.py:47`): contact_sheet.py computes scale=360:trunc(360/dar/2)*2 without a max(2, ...) floor (unlike pair_event_frames.py:54), risking zero-height filter failure on ultra-wide aspect ratios.
- Fix: Add scripts/test_contact_sheet.py with synthetic FFmpeg planted-defect cases (existing output dir refusal, invalid --every, missing stream, timestamp manifest accuracy) and guard height with max(2, ...).

### M13_consistency_composition: 8.5
- Deduct -1.5 (`skills/motion-film/SKILL.md:49`): SKILL.md:49 invokes reconcile-metric and references/narration.md:48 invokes deslop, but neither is declared in packs.json companions for motion-film, and reconcile-metric has no absent-companion fallback.
- Fix: Declare companion dependencies in packs.json (or make reconcile-metric explicitly optional with fallback) and replace step-number references with heading anchors.

### M14_writing_style: 9.0
- Deduct -1.0 (`skills/motion-film/SKILL.md:26`): SKILL.md steps 1-6 (L26-116) and references/narration.md:67-88 form dense 15-to-22-line unbroken prose walls that impede quick scanning.
- Fix: Break dense multi-branch step paragraphs in SKILL.md and narration.md into short scannable bullet lists and routing tables.

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/motion-film/references/export-checks.md:45`): Operational references embed version-specific CLI/API behavior ('ffmpeg 9 removed -filter_complex_script' in export-checks.md:45 and 'in 4.0.535' in remotion.md:23) without observation dates or recheck triggers in those files.
- Fix: Add observation dates and recheck triggers beside version-specific ffmpeg 9 and Remotion 4.0.535 notes in export-checks.md and remotion.md.

### M16_behavioral_evidence: 5.5
- Deduct -1.0 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA: 5/5 positives, 5/5 near-miss negatives (single harness; Codex unavailable, Antigravity batch not run).
- Deduct -3.5 (`docs/verification.md:87`): Bundled script tests exist for 4 of 5 helpers, but contact_sheet.py is untested and no paired with-vs-without-skill evaluation graded by a separate judge exists at the current revision.
- Fix: Harden description boundaries (5/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
