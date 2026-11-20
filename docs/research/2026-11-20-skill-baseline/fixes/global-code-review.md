# Fixes for global-code-review

Mean 8.88, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 4: Add a 'not for' clause to the description: report-only; to edit use simplify-code; for removing dead or overbuilt code use delete-first; for AI-authoring defect classes use audit-ai-code; for unchanged code use review-source. In the body Scope section, name review-pr / review-pending-changes / review-recent-commits as the defect-and-verdict reviews and state that GCR is the standards-and-simplicity pass.
- **token_economy** 9: Move the partial-clone/filter rules (lines 25-31, 56-58) into a reference loaded only when the repo is a partial clone or has filter attributes; keep the spec routing in one place (the Scope section).
- **procedural_clarity** 8.5: Give the concrete filter check (e.g. git config --get-regexp filter and git check-attr filter on the changed paths) with its pass/fail rule, and list exactly which later steps and header fields change for an uncommitted-work review.
- **completion_verification** 8.5: Add a 'Checks and limits' section to the template (checks run/failed/not run, scope gaps, drift) and a step to confirm each finding at its file:line in the pinned head before reporting.
- **currency_consistency** 9: Name the actual receiving skill (for example land-pr or a project-owned spec review) or say plainly that no catalog skill covers spec conformance.
- **evaluation_readiness** 6: Add a small eval set: a fixture diff with a planted one-caller abstraction and a planted standards violation, a user-vs-repo standards conflict, and a no-user-file case, each with assertions on classification, verdict and the 'Standards:' header.
