# Hardening fixes: deslop-ui

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.719` | Min score: `2.5`
- Blockers: 1

## Blockers
- skills/deslop-ui/scripts/ui-tells.sh:51 uses perl -ne magic 2-arg ARGV <> open on untrusted filenames and passes $@ to find without dash-prefix protection.

## Metrics below 10.0

### M02_sibling_boundaries: 5.5
- Deduct -1.5 (`skills/deslop-ui/SKILL.md:3`): P019 auto-auto overlap with app-verifier is excluded only in app-verifier's description; deslop-ui omits it.
- Deduct -3.0 (`skills/deslop-ui/SKILL.md:3`): P052 high-risk auto-auto overlap with deslop over web UI copy has no routing tie-breaker in either description or body.
- Fix: Add an explicit routing tie-breaker in description separating UI visual/structural deslop from copy-only deslop (deslop) and app launch/verification harness setup (app-verifier).

### M07_procedure: 9.5
- Deduct -0.5 (`skills/deslop-ui/SKILL.md:70`): Step 6 is tagged '(edit mode)' but Step 7 (Verify) is not, leaving unclear whether audit mode skips directly from Step 5 to Step 8.
- Fix: State explicitly at Step 5 or Step 6 that audit mode skips Steps 6 and 7 and proceeds directly to Step 8.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/deslop-ui/SKILL.md:39`): Procedure does not state a stop/refusal path for missing, empty, or non-UI target inputs before starting the mechanical pass.
- Fix: Add a check in Step 2 to stop and report when requested paths are missing or contain no web UI surfaces.

### M10_safety_authority: 9.0
- Deduct -1.0 (`skills/deslop-ui/SKILL.md:40`): Instructs exercising all routes and states without barring form submission or real-data mutation, and does not state that edit mode does not authorize commits or pushes.
- Fix: Add explicit rules forbidding form submissions, real-data mutations, or permission changes when exercising states, and note that edit mode does not authorize commits or pushes.

### M11_bundled_code: 7.5
- Deduct -1.5 (`skills/deslop-ui/scripts/ui-tells.sh:51`): ui-tells.sh uses perl -CSD -ne (magic 2-arg ARGV <> open, unsafe on filenames starting with '|'), passes unguarded targets to find -H without option separation, and omits .css/.scss from the V8 emoji find predicate.
- Deduct -1.0 (`skills/deslop-ui/SKILL.md:96`): SKILL.md documents scanning (tsx, jsx, vue, svelte, html, css), drifting from ui-tells.sh INCLUDE extensions (which also scan ts, js, scss, mdx) and the V8 find list (which skips css, scss).
- Fix: Replace perl -ne with safe file opening (or Python stdlib / Perl <<>>), guard dash-prefixed targets in find, align the V8 extension list with INCLUDE, and update SKILL.md:96 to match.

### M13_consistency_composition: 8.5
- Deduct -1.5 (`packs.json:91`): SKILL.md invokes fit-surface's browser collector and catalog.md invokes deslop, but packs.json declares no companions for deslop-ui.
- Fix: Declare fit-surface (and deslop if kept in the same pack or moved to explicit optional handoff) in packs.json companions or clarify the standalone contract consistently.

### M15_freshness_provenance: 7.5
- Deduct -1.5 (`skills/deslop-ui/references/catalog.md:4`): Pattern catalog source line cites five upstream works including Anthropic's frontend-design skill without URLs, licenses, or full immutable revisions.
- Deduct -1.0 (`skills/deslop-ui/references/catalog.md:4`): Pattern catalog source note omits local departures and a recheck trigger.
- Fix: Expand the source note in references/catalog.md to include upstream URLs, full commit SHA for frontend-design, licenses, local departures, and a recheck trigger.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or near-miss should-not-trigger trace at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled scanner tests pass, but no paired with-vs-without-skill evaluation graded by a separate judge exists at the current revision.
- Fix: Run fresh-session trigger traces and a paired with-vs-without-skill rendered UI evaluation with an independent judge, and record them in docs/verification.md.
