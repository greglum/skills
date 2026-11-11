# Five agent-skills repositories from Brucky's roundup

November 8, 2026 (Pacific). Focused URL round. The session researched the post, checked
its five repository links at the default-branch revisions returned by GitHub, and chose
one local skill change. The isolated checkout used `31476093963069cc354c65e312014ab5af807d28`,
the recorded `origin/main`. Shared `main` was at `73ea2fd` with an unrelated untracked
`.claude/` directory. The session owned the isolated checkout and research files only.

## Source coverage

| Source | Evidence and limits |
| --- | --- |
| [Brucky, November 8 at 20:59 UTC](https://x.com/danikkk_wqs/status/2119535297541070962) | Direct reader returned 403 and exact ID and phrase searches found no author copy. Initial helper DNS failed. Approved public retrieval returned a truncated [official embed](https://publish.x.com/oembed?url=https%3A%2F%2Fx.com%2Fdanikkk_wqs%2Fstatus%2F2119535297541070962&omit_script=1) and the complete-looking [secondary text and link facets](https://api.fxtwitter.com/2/status/2119535297541070962) through the closing line. The in-app browser was unavailable. The available Chrome extension was not used. First-party body coverage remains partial. Rights unestablished. |
| Post links | The secondary facets expand `AmtWH9JDco`, `1f2tlQ4NO0`, `qCsWTtnkUq`, `SG7k1XpYrK`, and `mJQYjqMlFb` to the five GitHub repositories below. The official embed's [other shortlink](https://t.co/ILHWwmxwOy) redirects to the [quoted post](https://x.com/danikkk_wqs/status/2113001913662734619). Its October 21 [Second Brain Article](https://x.com/i/article/2112980660566851585) is a separate setup guide. Checked its title and section outline through the secondary payload. Its implementation, links and media were deferred because the roundup does not rely on them for its five repository claims. |
| [Attached video](https://x.com/danikkk_wqs/status/2119535297541070962/video/1) | Fetched the 21-second public MP4 and sampled frames at two-second intervals. The frames show stylized examples and repository counters, including examples for each of the five projects. The sampled visuals do not establish successful native execution. Audio, full playback, and replies were outside the evidence used. Rights unestablished. |

## Claims and local capability

The source inspection covered relevant instructions, file trees, licenses and working
parts named below. It did not cover every file in the five repositories or execute their
scripts. Dates in the table are the pinned commits' dates, except where noted.

| Source and pin | What the evidence supports | Local coverage and decision |
| --- | --- | --- |
| [Matt Pocock](https://github.com/mattpocock/skills/tree/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d), October 31, MIT | The README describes a personal collection. The reviewed `tdd`, `to-spec` and `code-review` entry points provide test-first slices, spec synthesis and standards/spec review. The pack has plugin and file-copy install paths. Daily use of the exact public folder is unverified. The [skills.sh listing](https://skills.sh/mattpocock/skills) shows a cumulative per-skill counter. It does not identify unique users or validate the post's historical count. | **Retain** the overlapping procedures. The Mac already has personal `tdd` and `code-review` skills. The portable [to-spec](../../skills/to-spec/SKILL.md) owns the spec here. A new pack would add duplicate routes for these jobs. |
| [Addy Osmani](https://github.com/addyosmani/agent-skills/tree/301b02b12bff98e4688e6984af6556802322bbde), November 1, MIT | His [biography](https://addyosmani.com/bio/) confirms he works on Claude Code. The repository is a separately maintained 25-skill pack with host adapters. Its spec, review, TDD, doubt-driven and source-driven instructions cover stages and checks. Employment does not establish that the pack is Anthropic's internal configuration. | **Retain** the existing split among `to-spec`, `global-code-review`, `verify-and-stop` and the personal TDD skill. The stage descriptions and source checks do not supply a missing product workflow here. |
| [Osmani's evaluation runner and cases](https://github.com/addyosmani/agent-skills/tree/301b02b12bff98e4688e6984af6556802322bbde/evals), same pin | `scripts/run-evals.js` implements a deterministic lexical ranking check and a separate model-backed path with trace grading. The repo also ships native Claude plugin cases with controls. Its eval README records a test-first trigger that changed across Claude versions with the same clause. Lexical ranking is a proxy, and the reported native results apply to those versions and prompts. | **Gap** in [harden-skill](../../skills/harden-skill/SKILL.md). It documents positives and near misses, inspects bundles, and imports Codex receipts. It has no comparable catalog routing runner or ready-to-run Claude native case pack. Start with one real misroute, paired natural requests and near misses, pinned client/model, and actual invocation traces. Accept only when the target triggers and the adjacent workflow still wins where appropriate. Build a reusable runner after repeated cases justify its fixtures and upkeep. |
| [Cloudflare audit](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8), September 14, MIT | The public skill traces surfaces, assigns hunters and fresh verifiers, and packages separate findings and coverage validators. [Grant Bourzikas's June 18 account](https://blog.cloudflare.com/build-your-own-vulnerability-harness/#it-all-starts-with-a-skill) attributes the 128 repositories to the later fleet harness and reports limited coverage in a single run. The public pin contains the single-repository workflow. No matched independent audit of its recall or false positives was located. | **Gap** in [security-audit](../../skills/security-audit/SKILL.md). Independent challenge and source coverage are already procedural. The local SARIF reader accepts an existing scanner result. It cannot validate the audit's own findings or prior-run coverage. With a recurring consumer, define its minimum fields and validate one sanitized report pair offline. Require rejection of duplicate IDs, missing references, and inconsistent evidence or verdicts. Keep source and runtime verification separate. A second schema would add maintenance before there is a consumer. |
| [Steph Ango and Obsidian contributors](https://github.com/kepano/obsidian-skills/tree/3ccff5338ea700537839b21900aa5358a0402c98), September 15, MIT | [Obsidian](https://obsidian.md/about) identifies Ango as CEO. The Markdown and CLI guides cover vault files and targeting. Bases and Canvas are distinct formats, as the [JSON Canvas 1.0 spec](https://jsoncanvas.org/spec/1.0/) also shows. Syntax guidance does not guarantee that an agent writes correct notes in every vault. | **Retain** the personal Obsidian workflow for Markdown and the CLI. Its source note pins this exact revision and its read-only checker serves the Second Brain contract. Bases and Canvas are outside that contract. For a requested artifact in either format, use the official format and verify the file in Obsidian. |
| [Google Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model/tree/e9e1f06aa4e26e95cd4ed37210a0632202c429e9), November 7, Apache-2.0, no NOTICE in the inspected tree | The `egm-review` entry point and comprehension persona organize fresh-context reviews and ask the reader to explain the design before criticizing it. The [October 22 announcement](https://opensource.googleblog.com/2026/10/introducing-elephant-goldfish-model-plugin.html) confirms the public launch date and reports internal use. Its adoption claim is first-party. The repo's fixture records establish execution in tested hosts and configurations. A separate conversation is not a sandbox or a guarantee that host instructions are excluded. | **Adopt** one handoff check in [to-spec](../../skills/to-spec/SKILL.md). Its existing decision and testing sections already address implementation readiness. The added check exposes relationships and constraints that were clear in conversation but missing from the draft. Use an authorized independent reader when available, with author review as the named fallback. |
| Full EGM installation as a catalog default | Upstream supplies a real multi-stage workflow, personas and host adapters. Its documentation describes host-specific isolation and permission limits. | **Reject** a standing catalog default. The local need is one handoff check. A full install would add a second spec lifecycle, a new review loop, and host-specific execution and permission maintenance. |
| Popularity and broad productivity claims | GitHub and skills.sh provide changing counts with different scopes. Independent [SkillsBench v4](https://arxiv.org/abs/2602.12670v4) reports an average gain for curated skills in matched runs across 87 tasks and 18 model/harness combinations, with gains varying by combination. It did not compare these five packs. [Anthropic's context engineering discussion](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) describes the mechanism and tradeoffs of splitting context, without testing this spec procedure. | **Reject** stars, install totals, employer affiliation and internal fleet figures as evidence of comparative effectiveness. Searches for matched tests of the specific EGM handoff check found none. |

## Applied change and follow-up

One adoption, three retained practices, two tooling gaps and two rejects. The spec
handoff check runs before delivery of a substantial spec. The author compares an
independent reader's explanation with agreed requirements, clarifies material gaps, and
leaves unsettled owner decisions visible. It reuses the existing spec and review authority.
The source note records the pinned influence and local differences. No upstream code,
prompt wording, template, media or asset is included. The README points to the source note
inside the installable bundle because the public archive excludes this research directory.

Recheck after a real handoff miss or a paired comparison on synthetic specs. One useful
case has a missing prerequisite that changes the implementer's verification. Include a
complete spec to check false blockers. Use the same inputs and host settings in both arms
and compare the resulting spec against agreed requirements. Native selection, skill/control
outcomes, third-party install and execution, and publication are **NOT RUN**.

## Validation

**PASS** for `sh scripts/verify.sh`. The validator checked 53 skills with zero errors and
the bundled Python and JavaScript suites passed. **PASS** for the final catalog and diff
checks. These results cover structure and existing fixture cases.

## Process notes

The shortlink shown in X's official embed points to the quoted Article's containing
post. The repository links come from the long-post facets. The platform counters and
SkillsBench search summaries also vary by snapshot. Use the pinned paper version and
keep dated platform figures separate from behavioral evidence.
