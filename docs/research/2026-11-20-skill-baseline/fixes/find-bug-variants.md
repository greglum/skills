# Fixes for find-bug-variants

Mean 9.59, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 9: In the description, add 'For a fresh source review use review-source; for modeling lifecycle or event-order state use state-machine-audit.' The security-audit pair is already resolved in both descriptions (security-audit SKILL.md:3).
- **evaluation_readiness** 7: Add a small fixture repo with one seed, two planted true variants and one safe lookalike. Add eval cases asserting each is classified correctly and the report bounds its absence claim, plus trigger queries that should load the skill and queries that should go to review-source or security-audit.
