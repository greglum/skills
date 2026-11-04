### review-integration

**refine**, P1, confidence medium. Local evidence: `skills/review-integration/SKILL.md:20`, `skills/review-integration/SKILL.md:36`, `skills/review-integration/references/focus-areas.md:7`.

**Fresh design.** Keep the explicit integration audit entrypoint but make its distinctive deliverable a boundary matrix: source schema, serializer/wire shape, client validation and consumer behavior. Input is the requested integration scope plus supplied captures or separately authorized execution. Output is reachable mismatches with exact owner and compatibility constraints. Share conceptual review record fields with review-source, without creating a shared runtime package for prose. Stack-specific transport capture should stay in project tools.

**Reason and distinct value.** This skill adds real domain reasoning around omitted versus null keys, discriminated payloads and transformations that type checks alone miss. It should not be absorbed solely because review-source can inspect the same files. A fresh design should reduce the generic review preamble and put wire-proof requirements first. No implementation here validates an OpenAPI schema or fetches live replies. Scope is about integration behavior, not imposing API-first redesign on existing systems.

**Alternatives checked.** [SDLC API contract design](https://github.com/shafibabar/SDLC-Artifact-Factory/blob/53af4ce5a79c5fe9b255c5a6c4d26ebbfb29be9d/skills/api-contract-design/SKILL.md): Defines an API-first OpenAPI contract and names scaffold/validation scripts. Design workflow, not observed live wire conformance; AGPL-3.0, code reuse not proposed. [Matt Pocock code-review](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/code-review/SKILL.md): Separates standards and originating-spec review. Diff-based review, not complete client/server integration inventory.

**Strongest counterargument.** A boundary matrix can duplicate contract tests already maintained in the project. Keep it limited to the actual requested paths and gaps; an audit must not become a schema migration merely to simplify the report.

**Preserve.** Explicit read-only audit; Unknown external consumers preserved; Client/server validation roles remain distinct; Source, captures and runtime proof separated.

**Acceptance trial.** Audit an omitted-null serializer, envelope-only validation and intentional naming transform; Confirm only reachable mismatches become findings; Unseen live behavior remains unverified.

**Next step.** Reuse pending execution-boundary clarification, then test a shorter contract-first audit format.

**Pending-work boundary.** Pending entrypoint already states source review does not authorize executing project code or live API calls. Do not report that omission as untouched work.
