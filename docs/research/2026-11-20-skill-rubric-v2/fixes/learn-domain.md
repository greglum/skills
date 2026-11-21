# Hardening fixes: learn-domain

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.781` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/learn-domain/SKILL.md:3`): Minor phrasing ambiguity: references non-catalog skill '(domain-modeling)' and frames scope narrowly as 'at the start of a data project', missing general unfamiliar-domain queries.
- Fix: Replace '(domain-modeling)' with plain prose ('codebase terminology/ADRs') and broaden phrasing to cover any unfamiliar industry or subject.

### M02_sibling_boundaries: 5.5
- Deduct -0.5 (`skills/learn-domain/SKILL.md:3`): Overlap pair P070 (auto-auto with extract-documents): only learn-domain disambiguates in description; extract-documents omits learn-domain.
- Deduct -3.0 (`skills/learn-domain/SKILL.md:3`): Overlap pair P077 (auto-auto with find-docs): neither description nor body distinguishes domain onboarding from version-specific API/tool docs lookup.
- Deduct -1.0 (`skills/learn-domain/SKILL.md:3`): Overlap pair P096 (auto-explicit with onboard-data): automatic learn-domain omits onboard-data from its description and body.
- Fix: Exclude version-specific API/CLI docs (find-docs) and note the combined explicit workflow (onboard-data) in description, and add learn-domain exclusions in extract-documents and find-docs.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/learn-domain/references/methods.md:22`): Rules for the four statuses, source authority ranking, and checker limits are repeated across SKILL.md, references/formats.md, and references/methods.md.
- Fix: Keep authoritative status and checker rules in SKILL.md and references/formats.md only; trim duplicate rule summaries from references/methods.md.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/learn-domain/SKILL.md:128`): references/methods.md and references/sources.md lack conditional load triggers ('read only when...'), and 5 test-fixture Markdown files sit unlinked in assets/ instead of scripts/fixtures/.
- Fix: Add conditional load cues for methods.md and sources.md, and either link the example fixtures or move test fixtures to scripts/fixtures/.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/learn-domain/SKILL.md:33`): Step 1 Intake does not state the default branch when the caller supplies only a topic name with no SMEs or documents.
- Fix: Add one line in Intake specifying how to proceed when the caller supplies only a domain name (use public authoritative sources if web access is permitted, mark SME roles as inferred/open).

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/learn-domain/SKILL.md:104`): Step 6 mandates manual spot-checking of high-weight Checked claims against sources, but Finish requires no observable receipt of which claims were spot-checked.
- Fix: Include the spot-checked Checked claim IDs/lines (or 'not spot-checked' with reason) in the Finish summary.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/learn-domain/SKILL.md:43`): No explicit stop/refusal condition when both supplied documents and web search are unavailable or blocked by privacy limits.
- Fix: Add an explicit stop condition in Intake/Sources when zero readable sources exist rather than producing vacuous or memory-filled notes.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/learn-domain/SKILL.md:18`): Instructs writing artifacts into repo docs or domain-notes/ without noting that file writes require scoped task authority and do not authorize commits or pushes.
- Fix: State explicitly that artifact writes stay within task-authorized local paths and never authorize commits or publication.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/learn-domain/scripts/check_domain_notes.py:27`): Narrow ROLE_WORDS allowlist in check_domain_notes.py flags legitimate two-word roles like 'Data Architect' or 'Principal Scientist' as answerer_not_role.
- Fix: Broaden ROLE_WORDS (e.g., architect, scientist, counsel, planner, coordinator, controller, superintendent) or limit person-name detection so common two-word job titles pass.

### M13_consistency_composition: 8.0
- Deduct -1.5 (`skills/learn-domain/SKILL.md:42`): Undeclared companion: Step 1 uses extract-documents when PDFs, slides, or sheets are present, but learn-domain is not listed under companions in packs.json.
- Deduct -0.5 (`skills/learn-domain/SKILL.md:124`): Catalog terminology drift: SKILL.md and references/sources.md refer to 'domain-modeling' as an installed sibling skill, which does not exist in docs/catalog.md.
- Fix: Declare extract-documents as a companion of learn-domain in packs.json (or clarify it as optional outside the companion contract) and remove the assumed catalog reference to domain-modeling.

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/learn-domain/references/sources.md:4`): Upstream revisions use 7-character short SHAs and all revisions, licenses, and paper citations remain marked 'pinned by research lane 2026-11-20, not rechecked', with missing year/venue/URL for Klein & Hoffman and URLs for Koesten and Sambasivan.
- Fix: Verify upstream repos against primary sources using full 40-char commit SHAs and add publication years/DOIs or URLs for every cited paper.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or near-miss should-not-trigger invocation trace recorded at current revision.
- Deduct -3.5 (`docs/verification.md:42`): Bundled script/fixture tests exist, but no paired with-vs-without-skill behavioral eval graded by a separate judge exists at current revision.
- Fix: Run fresh-session trigger traces and an independently judged paired with-vs-without-skill domain-onboarding eval, then record results in docs/verification.md.
