# guided-review

**REFINE · P2 · medium confidence.**

This skill explains a change to a human rather than issuing a defect verdict. Its stronger local contract covers immutable snapshots, every hunk and artifact kind, source anchors, chapter checkpoints and unchecked human completion. It ships a Markdown procedure, not a renderer.

Local evidence: `skills/guided-review/SKILL.md:19-53`, `skills/guided-review/SKILL.md:55-103`, `skills/guided-review/references/guide-format.md:1-62`.

Alternatives:

- [plannotator contributors](https://github.com/plannotator/guides/tree/3fc8c845ef66f0743ec472785aa5f9b7fcda9e21): The primary guide skill documents chaptered guide.json plus a portable HTML export with inline real diffs and explicit file coverage. Limit: Renderer implementation and runtime were not inspected; its git add -N/check-out recipes would violate our read-only guide contract. Reuse rights are unestablished.

- [warpdotdev contributors](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208): pr-walkthrough defines standalone visual views, tours and exact diff anchors. Limit: It is much broader and D3-oriented; actual rendering and graph correctness were not exercised.

**Greenfield design.** Keep Markdown default. When a user needs a shareable guide, produce the same chapter/coverage model in a checked local HTML artifact through an existing trusted renderer. Preserve raw Git scope without staging files, and bind the guide and human state to its exact revision.

**Decision.** Refine delivery with a proven optional structured guide adapter if this output is repeatedly requested. Do not rebuild into a graph-only product or replace evidence with attractive navigation.

**Counterargument.** The current local skill is already more thorough than the external guide contract. A renderer adds maintenance and could distract from the human reading purpose.

**Keep and migrate.** Read-only index and source; Complete diff/hunk coverage with gaps; A guide is not approval, human sign-off or CI proof.

**Acceptance trial.** A deleted/renamed/binary mix reconciles against original scope; Changing head makes the saved guide stale; Optional HTML has working offline links and no unapproved upload.

**Next action.** Trial a requested guide artifact with the existing Markdown model; assess an owned renderer only after a repeat consumer need.

**Excluded pending work.** No same-skill entrypoint change was observed in the excluded pending checkout.

[Lane method and source ledger](../workflow.md).
