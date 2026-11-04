### to-spec

**refine**, P1, confidence high. Local evidence: `skills/to-spec/SKILL.md:12`, `skills/to-spec/SKILL.md:25`, `skills/to-spec/SKILL.md:91`, `skills/to-spec/references/ai-system-contract.md:1`.

**Fresh design.** Keep the conversation as input and produce the smallest implementation contract that preserves product intent, boundaries, decisions and observable acceptance. Prefer concise behavior/state examples over a compulsory long user-story list. Let routine repository details remain implementation choices; only material product, contract, authority or risk ambiguities become owner questions. Use a conditional AI-system/API annex when the task actually needs it. Publication remains a separately bound output action.

**Reason and distinct value.** Current local departures improve upstream by allowing complete local drafts and preserving target-specific authority. The remaining strict Decision Budget wording treats any unlisted routine detail as incomplete, which can create needless stalls. Pending local work already corrects that issue, so the right next action is deliberate review of that patch, not a second rewrite. A fresh spec should reference exact evidence where decisions depend on it without freezing incidental code layout.

**Alternatives checked.** [Matt Pocock to-spec](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/to-spec/SKILL.md): Conversation-to-spec with detailed user stories, decision sections and issue publication. Requires particular tracker/setup conventions and explicit native invocation upstream. [SDLC API contract design](https://github.com/shafibabar/SDLC-Artifact-Factory/blob/53af4ce5a79c5fe9b255c5a6c4d26ebbfb29be9d/skills/api-contract-design/SKILL.md): Produces a machine-readable API contract with concrete compatibility decisions. Specialized design output, not a whole implementation spec; scaffold implementation unverified.

**Strongest counterargument.** Overcompressing stories or decisions can hide edge states and let implementers infer product behavior. Some regulated or integration-heavy work needs a fuller artifact. The format should scale with unresolved risk rather than be minimized by default.

**Preserve.** No new interview after context is sufficient; No invented tracker/labels; No publication without identified authority; Acceptance remains externally observable.

**Acceptance trial.** Compile one feature conversation and one refactor into local specs; Allow routine names without asking again; Preserve one unresolved product decision explicitly; Verify authorized issue identity before reporting it.

**Next step.** Review and adopt the existing pending Decision Budget correction separately; trial the reduced format.

**Pending-work boundary.** Pending to-spec already removes a generic story example and permits routine naming/internal choices under repository rules. This is acknowledged work, not a new discovery to reimplement.
