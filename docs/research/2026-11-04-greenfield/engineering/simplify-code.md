### simplify-code

**refine**, P2, confidence medium. Local evidence: `skills/simplify-code/SKILL.md:10`, `skills/simplify-code/SKILL.md:21`, `skills/simplify-code/SKILL.md:33`.

**Fresh design.** Keep a portable whole-scope simplification contract, not a duplicate generic clean-code reviewer. Input is explicit files/directories, filters and edit/audit mode; output is a complete file disposition and smallest owner-level changes with preservation evidence. Use native diff simplification for an already bounded Claude change when it meets the request. Keep current comment-only routing separate and explicit; avoid expanding the skill into writing or architectural planning.

**Reason and distinct value.** The local value is named unchanged source, recursive inventory, dry-run/filter controls and behavior preservation. These are not demonstrated by the native command merely sharing a word. A fresh design should front-load those differences and cut generic style advice already enforced by project conventions. Neither the native command nor architecture source justifies deletion. A future retirement decision needs task-level evidence that these unique branches are unused or redundant.

**Alternatives checked.** [Claude Code bundled run/verify/simplify](https://code.claude.com/docs/en/skills#run-and-verify-your-app): Claude documents bundled simplify and optional named-skill commit integration. Native availability is harness-specific and does not establish recursive arbitrary-scope behavior. [Matt Pocock architecture review](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/improve-codebase-architecture/SKILL.md): Deepening review focuses on ownership, change hotspots and meaningful abstraction boundaries. Broader architecture exploration, not behavior-preserving directory cleanup.

**Strongest counterargument.** Most routine simplification is a strong base-model task, and native workflow may cover the common diff case more cheaply. A second discovered entrypoint can still be redundant when users never request the broader branches.

**Preserve.** Behavior/error/concurrency contracts preserved; Dry run changes nothing; Generated/test scopes respected; Lint is not behavioral proof.

**Acceptance trial.** Compare native/diff and local/directory requests on unchanged files; Include a shallow wrapper that protects authorization; Ensure complete coverage and no unnecessary extraction.

**Next step.** Narrow discovery copy around portable directory-scope value; test selection before retirement.

**Pending-work boundary.** Pending compatibility metadata already describes unavailable behavioral proof; no parallel fix needed.
