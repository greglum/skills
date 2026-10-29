# Grim Prompter threat-modeling assessment

Observed October 29, 2026, Pacific/Honolulu. Focused URL harvest from the October 28
post, not a catalog sweep. Base branch `main`, SHA
`af840cbd8c29f1b3694e60915addd443bb2d0a27`. Initial checkout clean. This session is the
single integration owner; three independent workers read sources without editing. Other
listed worktrees are excluded. State, upstream checkout and check logs are in session scratch.
Initial authority covered local assessment, bounded edits and checks. The follow-up now
authorizes review, revision, commit, push, PR and merge to private `greglum/skills`, then
a website-repository run and a further skill iteration. No installation or public disclosure.

## Result

Grim Prompter is a useful procedural library with architecture-specific prompts and detailed
model handoffs. It is not an executable scanner or a model validator. Its breadth exceeds
our existing audit guidance. Three bounded improvements extend security-audit; two larger
capability gaps remain. No independent benchmark of this library surfaced, and no accuracy,
speed, completeness or security certification is established.

## Source coverage and rights

| Source | Identity and inspected scope | Rights and disposition |
| --- | --- | --- |
| [Seed post](https://x.com/RoundtableSpace/status/2115734132345163819), 0xMarioNawfal / RoundtableSpace | Full body recovered in native Safari: opening identifies Jim Manico, closing supplies installation commands and invocation. Displayed 11:15 PM, October 28, 2026; display timezone unknown. No body truncation in this recovery | Rights unknown; discovery and claims only |
| `https://t.co/ZtLCmFKCHO` | Safari exposed `https://github.com/jmanico/grim-prompter.git`; preview repeats that destination | Sole substantive outbound source; inspected below |
| [Grim Prompter](https://github.com/jmanico/grim-prompter/tree/076ec0d32c9eec0e09bfdee22b57121f49b26022), Jim Manico | Pin `076ec0d32c9eec0e09bfdee22b57121f49b26022`, commit October 28, 2026, 19:46:44 UTC. README, LICENSE, skill entrypoint and runbook; selected artifact-contract, change-reviewer and tool-credential-boundaries sections; directory counts | MIT, copyright 2026 Jim Manico. Original synthesis only; no upstream prose, prompts, schema or code bundled |
| [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) | System Modeling, Response and Mitigations, Review and Validation | Independent method guidance; living page observed above; no text copied |
| [OWASP practical threat modeling](https://devguide.owasp.org/en/04-design/01-threat-modeling/07-practical-threat-modeling/) | Challengeable assumptions, ongoing refinement, incremental scope | Same OWASP evidence family as the cheat sheet; not independent experiments; no text copied |
| [MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) | Version 2025-11-25, discovery metadata, update notifications and security considerations | Protocol behavior, not prevention proof; no text copied |
| [Invariant Labs](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks), April 1, 2025 | Tool-description attack and two Cursor experiments, plus described later-definition changes | Independent primary experiments, security-vendor incentive; results limited to demonstrated conditions; no payloads copied |

The web reader returned a cache miss. The in-app browser was disabled in Work settings.
Inventory found native Safari, which recovered the full post without login or settings
changes. Installed Chrome was not used. Replies, profiles and X navigation were excluded.
The GitHub card was not a separate source. Repository installation links, method citations,
logo and unrelated architecture prompts were not recursively reviewed. The source's MCP and
Invariant links were followed because they support an adopted lesson. No source commands,
installers, model calls or live probes were executed. A scratch clone served static reading.

## Claims and independent research

Searches included `grim-prompter threat modeling limitations evaluation`, exact-name benchmark
searches, and OWASP guidance on assumptions, controls and trust boundaries. Search results
repeating the README were not counted as corroboration. A paper about another LLM tool was
only a lead and is excluded from adoption evidence. Worker NIST leads were not needed for the
final decisions and were not counted as parent-verified sources.

| Consequential claim | Checked evidence | Verdict and local consequence |
| --- | --- | --- |
| 36 architecture workflows and 29 analysis prompts | Counted 36 quick files, 36 deep architecture folders and 29 method files at the pin; README architecture/method sections | Supported as inventory, not 36 tested integrations or complete method coverage. G1 |
| Walks an agent through code-grounded architecture, threats and controls | runbook:55-96 inventories source evidence; 117-142 defines file handoffs and checks | Supported as instructions. No executable analysis or validator is shipped. R1/G2 |
| Every finding is traced to actual code | Runbook requires locators, but also permits design hypotheses and caller/documentation claims | Requirement, not observed output guarantee. Preserve evidence type and unknowns. A1/X1 |
| Controls and change history improve review | artifact-contract:108-118 distinguishes control evidence; change-reviewer:20-36 binds the baseline and scenario identity. OWASP independently supports assumptions, revisiting models and validating mitigations | Supported method rationale, no measured benefit from these particular prompts. A1/A3 |
| Agent tools need more than a prompt-injection check | tool-credential-boundaries:13-46 separates metadata, caller and backend authority. MCP defines discovery/updates; Invariant demonstrates poisoned descriptions steering tools in tested Cursor conditions | Supported mechanism; actual client exposure and effect need separate evidence. A2 |
| Free library means free or reliable execution | MIT licenses the library; execution still uses the user's harness and account | No cost or quality conclusion follows. X1 |

## Capability comparison and decisions

| User outcome | Upstream mechanism | Existing local coverage | Decision |
| --- | --- | --- | --- |
| Bound and challenge a security review | Runbook, evidence guide, staged challenge instructions | security-audit scope, reachable-path investigation, refutation, synthetic proof and remediation stages; SARIF reader supplies scanner-result interpretation only | R1 retain at that scope |
| Distinguish a control claim from verified protection | Artifact contract's evidence states | Audit checks guards and live/source limits but did not explicitly grade controls | A1 adopt in system-mapping step |
| Audit effective tool authority and metadata steering | Conditional tool credential checklist | AI coverage row was broad, without the caller-to-backend trace or discovery updates | A2 adopt in coverage reference |
| Review a change against an existing threat model | Change-reviewer instructions preserve baseline, IDs, evidence and history | Stable finding IDs existed, but no baseline-specific procedure or discovery text | A3 adopt a conditional baseline-review reference and trigger/navigation changes |
| Select among many architecture and formal method prompts | 36 architecture sets, 29 method prompts and selectors | General coverage lanes, not equivalent architecture/method procedures | G1 gap |
| Carry and reconcile cumulative typed models | Detailed artifact contract, stage envelopes and identity/change rules | Evidence ledgers and SARIF interpreter; no cumulative threat-model contract or reconciler | G2 gap |

Applied adoptions (3):

- A1 distinguishes documented claims, proposed design, observed implementation and tested
  enforcement. Each needs evidence and path limits; a parse check does not prove effectiveness.
- A2 extends the AI/tool lane to discovery metadata, updates, downstream principal/grants and
  runtime credential access. Shared authority is an exposure question, not automatic proof
  of exploitability. No credential values or live enumeration are needed.
- A3 adds a format-neutral baseline procedure. It binds revisions, checks affected unchanged
  dependencies, preserves IDs and counterevidence, and distinguishes resolution from retirement.
  It records design hypotheses separately from confirmed vulnerabilities. Description and
  workflow routing expose the new use case.

The existing security-audit owner is also the simplest fresh design: mapping, challenge and
remediation already belong there. A conditional reference avoids adding another skill or
forcing a large JSON contract on ordinary audits. Maintenance is limited to that procedure,
two owner refinements and provenance/navigation. No copied implementation or fixed worker
layout is introduced.

Retain (1): R1. Read the complete audit and its coverage and source references. Reachability,
intervening guards, self-review limits, authority and remediation states already have clear
owners. No extra copies of those rules improve them.

Gaps (2): G1 needs an actual named architecture or method task before selecting a bounded
procedure, the security-audit owner and adversarial fixtures with known expected outcomes.
Acceptance requires method-specific useful findings and false-positive review beyond the
current general audit. G2 needs a demonstrated model-exchange consumer, an agreed schema and
revision rules, plus fixtures for missing parents, dangling references, omitted scenarios,
redaction and incompatible versions. A future implementation must preserve safe history and
report incomplete reconciliation. Neither upstream nor local source ships a validator;
this adoption does not close that gap. Broad catalog expansion or a model-management product
would add substantial maintenance without a current consumer.

Reject (1): X1 rejects treating citations, prompt counts, author reputation, a free license
or installation instructions as proof of review quality, completeness or execution cost.
These are rejected inferences, not allegations that the author promised all of them.

## Applied paths and validation

Changed security-audit/SKILL.md, references/coverage.md, new references/baseline-review.md,
references/sources.md, docs/workflows.md, this report, source index, author registry and README.
README links the reusable procedure; research stays excluded from public source archives.

`sh scripts/verify.sh`: PASS, exit 0, catalog validator and every bundled suite.
`git diff --check`: PASS, exit 0.
`gitleaks dir . --redact --no-banner`: PASS, exit 0, no leaks found.
Independent static review: PASS, no material findings. This is not a blind behavior test.

No new automated tests are added
for documentation that would merely assert its own wording. Existing required suites remain.
Blind skill/control behavior evaluation, automatic selection and an actual threat-model run:
NOT RUN. The refinements' behavioral benefit remains untested. Explicitly invoke
`$harden-skill skills/security-audit` or `/harden-skill skills/security-audit` for that comparison.

## Process lessons, inherited queue and rechecks

Safari recovery worked as documented in the October 28 recovery round. This confirms one
more source recovery, not general reliability. No new skill-research rule is warranted.
Workers independently confirmed counts and identified the validator limitation; parent checked
adoption-bearing text, pin and license. Larger batched output clipped source sections;
recovered the relevant control, change-review and tool-boundary passages before adoption.
This repeats an already documented output-budget issue, so no duplicate rule was added.

Prior MotionClone reconstruction/comparison gaps, footage-adapter work and paired evaluations
remain open and outside this focused round. Recheck this assessment when source, license,
protocol or credential design changes, a real baseline-review task fails, or independent
accuracy evidence appears. No memory, provider, account, installed skill or publication target
was changed during intake. Delivery now proceeds under the follow-up authorization.

## Delivery review

Fresh independent owner/scope and source/license/privacy reviews approved the skill edits.
Both identified the stale authority statement, corrected here. Standards review and the
exact-head local-ci receipt are tracked with delivery; behavioral comparison remains unrun.
