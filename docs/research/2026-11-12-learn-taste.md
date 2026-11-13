# Learn Taste source assessment

Reviewed November 12, 2026 (Pacific). Private catalog base
`85fb3abff1ea33c0e86dd71824a77c9a19034594`.

## Evidence and decisions

| Source and claim | Evidence and limit | Decision |
| --- | --- | --- |
| [Learn Taste](https://aiforui.dev/skills/learn-taste), “What it does” and “What the skill proposed” | Emil Kowalski's November 12 page and [pinned MIT skill](https://github.com/emilkowalski/skills/blob/f7ce8c02d6e3c8f0d980a44c57bcc41a40254349/skills/learn-taste/SKILL.md) describe finding corrections, scoping them and keeping their reason. The example illustrates two corrections. It does not measure capture coverage, later use or improvement over time. | Adopt the correction-to-guidance workflow in [learn-taste](../../skills/learn-taste/SKILL.md), in original words. Include supported engineering and skill lessons as well as design. |
| [Prototyping](https://aiforui.dev/skills/prototype) and [Design Engineering](https://aiforui.dev/skills/emil-design-eng), companion links from the seed | Prototyping gives the user a choice among working variants. The design skill supplies interaction examples. Neither establishes that a choice generalizes or that agents later follow the recorded guidance. | Retain the specialist workflows. Treat an accepted choice as evidence at the scope of the choice. |
| [Gloaguen et al.](https://arxiv.org/abs/2602.11988), section 4 and appendix B | Their coding trials found that context files affected agent behavior, often increased cost and did not significantly improve success on the main comparisons. They did not test learned design guidance. | Adopt narrow ownership and remove duplication. Make no general effectiveness claim. |

The upstream bundle is an instruction file with no collector, evaluator or lint implementation.
Keep mechanical prevention with `encode-correction` and export intake with
`analyze-agent-history`. This workflow owns capturing durable judgment and correcting
guidance, including for skills. Allow implicit invocation. Use the task's existing authority
to decide whether to edit, preserve exceptions and leave inferred preferences open. The
website's prose and media have unverified reuse rights. No source text, code or media is
bundled. Course and newsletter links are outside the assessment.

## Source registry

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Emil Kowalski | Pinned MIT procedure. Original local wording and no copied site assets. | Upstream workflow or local trigger changes |
| Thibaud Gloaguen and coauthors | Repository-context evaluation, paraphrased. No paper text or benchmark assets redistributed. | Conflicting primary research or local trial |

## Pending private work at intake

The opening-questions and spec-handoff reports already match PR #82, which also carries
the recurring-audit work with stronger calibration and failure handling. The untangle
report and skill changes match PR #76. The two older detached review checkouts at
`d5c213e` were dispositioned in the readiness recovery in PR #72. Squash-merged branch
tips were checked by tree equality. No additional substantive patch needed importing
from these copies.

## Process lessons

The official site was unavailable through the web fetcher. Direct retrieval and the
pinned GitHub file recovered the full text. The page example and skill procedure answer
different questions, so both were needed to separate what the method does from claims
about future effectiveness.

## GregLum.com trial

Three independent lanes used the first draft against site revision `736404387`.
Design, engineering, and editorial review produced four owner-document edits covering
UX tiers and focus checks, browser recovery evidence, mixed demos, and film proof.
The second swarm caught a playback wording loophole and checked the other lessons
against their exceptions. Two reviewers found no remaining source issues at
`121e30c351fc4d66895eea107ef41f9d71b76ccf`.

The skill now distinguishes a published gate or accepted regression check from a
merged implementation. Either kind of evidence may describe behavior. Claiming a
user preference or rationale still requires attribution. It also tells the next
agent to replace partial guidance in place and test a nearby case where the rule stops.

## Native selection and matched trial

Two fresh Codex CLI runs received the same request and synthetic drawer review notes.
One had the final skill installed in the project's discovery directory and one had
no copy. The prompt named neither the skill nor the expected answer. The enabled
trace shows Codex reading the skill on its own. Both runs captured the accepted
Escape focus policy, including the removed-opener case, without generalizing an
unattributed timing edit or a one-off campaign color. The enabled run also widened
the existing guide pointer to cover drawer focus work. Both runs edited the supplied
notes. This is one paired observation. It does not establish selection reliability,
general effectiveness, or Claude Code behavior.
