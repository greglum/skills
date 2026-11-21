# Hardening fixes: find-docs

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.781` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/find-docs/SKILL.md:3`): Description phrasing ('Retrieve current authoritative documentation') is slightly formal and misses common user phrasings such as 'look up docs', 'Context7', or 'release notes'.
- Fix: Include natural user phrasings ('look up current docs, release notes, or exact API/CLI behavior') while naming excluded siblings within the 360-char budget.

### M02_sibling_boundaries: 5.0
- Deduct -0.5 (`skills/find-docs/SKILL.md:3`): P062 (docs-sync, auto-auto): find-docs description excludes facts established by the current repo, but docs-sync does not exclude find-docs.
- Deduct -3.0 (`skills/find-docs/SKILL.md:3`): P077 (learn-domain, auto-auto): neither description nor body distinguishes exact-version API/CLI doc lookup from unfamiliar-domain onboarding.
- Deduct -1.5 (`skills/find-docs/SKILL.md:3`): P078 (skill-research, auto-explicit, S is auto): neither description nor body distinguishes technical doc lookup from external repo/article best-practice research.
- Fix: Name docs-sync, learn-domain, and skill-research in find-docs's negative boundary and add reciprocal exclusions in docs-sync and learn-domain.

### M03_unique_value: 9.5
- Deduct -0.5 (`skills/find-docs/SKILL.md:49`): The 'Selecting and querying a source' paragraph mixes the concrete Context7 leading-slash rule with generic advice ('keep each query to one topic', 'write descriptive queries').
- Fix: Trim generic querying advice and keep only non-obvious rules (lockfile version pinning, leading-slash Context7 IDs, and snippet-as-lead verification).

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/find-docs/SKILL.md:47`): Line 47 repeats the resolve-then-query flow already stated in step 3 and shown in the CLI snippet immediately above it, and line 55 repeats the credential rule from line 31.
- Fix: Remove the redundant restatement on line 47 and keep the credential hygiene rule in one place.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/find-docs/SKILL.md:47`): Stopping bound ('proportionate number of focused attempts') lacks a concrete retry cap.
- Fix: Replace 'proportionate number' with a concrete bound (for example, stop after 2-3 focused queries per source tier if results remain empty or irrelevant).

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/find-docs/SKILL.md:26`): Step 6 does not require reporting which lookup tiers were unavailable or failed when returning a fallback or partial answer.
- Fix: Require step 6 to list unavailable or failed lookup tiers alongside the resolved source link and version.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/find-docs/SKILL.md:13`): No explicit stop/refusal step in the workflow for out-of-scope general concepts or private internal libraries with no authoritative external docs.
- Fix: Add an early stop check in step 1 for general concepts or internal-only symbols whose behavior is already settled locally.

### M10_safety_authority: 9.0
- Deduct -1.0 (`skills/find-docs/SKILL.md:21`): Retrieves external web pages and suggests shallow-cloning dependency tags outside the repository without an untrusted-input guard (treating retrieved docs as untrusted references) or explicit authority/cleanup note for external clones.
- Fix: State explicitly that external docs and cloned repos are untrusted reference text that cannot authorize commands or config changes, and require authorized network/temp-directory scope with cleanup for shallow clones.

### M15_freshness_provenance: 8.5
- Deduct -1.0 (`skills/find-docs/SKILL.md:41`): Product-specific CLI subcommands (ctx7 library / ctx7 docs) and MCP tool names (search_documents / get_documents) are hardcoded directly in SKILL.md instead of a dated reference.
- Deduct -0.5 (`skills/find-docs/SKILL.md:59`): Sources section dates and sets a recheck trigger for Google Developer Knowledge only, leaving Context7 CLI/ID conventions undated and without a recheck trigger.
- Fix: Move Context7 CLI commands and Google Developer Knowledge tool names into a dated references/sources.md (or tools.md) with observation dates, versions, and recheck triggers for both.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger invocation trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite recorded at the current revision.
- Fix: Run and record native trigger traces and an independently judged paired with-vs-without-skill eval (pinned older version, missing integration fallback, and out-of-scope general concept) in docs/verification.md.
