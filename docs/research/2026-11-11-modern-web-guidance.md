# Modern Web Guidance 1.0

November 11, 2026 (Pacific). Focused review of Philip Walton's November 10 release
article. The parent session chose and integrated the changes in an isolated local clone
on `research/modern-web-guidance`, based on the locally known `origin/main` at
`9956411467c3fbb363b39295de635b6bfd48f05c`. The primary checkout was behind that
revision and had overlapping edits to the README and both research indices, plus unrelated
skill edits and untracked files. All edits for this round are in the isolated clone.

## Source coverage

Observed November 11, 2026. The release article was read in full. Searches beyond the
seed covered MDN browser targets and progressive enhancement, modernization false positives,
package provenance and evaluation limits. Primary sources below supply the conclusions.

| Source | Coverage and rights |
| --- | --- |
| [Chrome release article](https://developer.chrome.com/blog/modern-web-guidance-v1), Philip Walton, November 10 | Read “Use the best web feature for the job,” “Scan your codebase,” and the runtime and evaluation claims. CC BY 4.0 for prose, Apache-2.0 for samples unless noted. |
| [Chrome documentation](https://developer.chrome.com/docs/modern-web-guidance), [modernization workflow](https://developer.chrome.com/docs/modern-web-guidance/modernization-workflow) and [Baseline](https://web.dev/baseline) | Reviewed scope, example rules, verification rubrics, and compatibility policy. Same evidence chain as the release. Documentation linked only. |
| [Distribution repository](https://github.com/GoogleChrome/modern-web-guidance), [package manifest](https://github.com/GoogleChrome/modern-web-guidance/blob/main/package.json), [skill](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/SKILL.md), [source repository](https://github.com/GoogleChrome/modern-web-guidance-src), [governance](https://github.com/GoogleChrome/modern-web-guidance-src/blob/main/GOVERNANCE.md) and [contribution guide](https://github.com/GoogleChrome/modern-web-guidance-src/blob/main/CONTRIBUTING.md) | The distribution manifest says 1.0.0 and Apache-2.0. The skill exposes guide lookup and scan commands. The GitHub tag, registry metadata and the version-pinned scanner implementation could not be retrieved. The inspected moving branches establish the documented interface, with exact package internals still unverified. No code, prompts or guide data copied. |
| [Evaluation dashboard](https://googlechrome.github.io/modern-web-guidance-src/) | The short link failed. The direct page exposed the controlled A/B methodology and grading notes. Individual result records and graders were outside this review. Linked only. |
| [MDN Baseline](https://developer.mozilla.org/en-US/docs/Glossary/Baseline/Compatibility), last modified August 27, 2026, and [MDN older-browser support](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Supporting_Older_Browsers) | Checked browser coverage, exclusions and progressive enhancement. MDN is also a project steward. Its compatibility definitions corroborate the browser-policy mechanism, without testing the product's effectiveness. [MDN licensing](https://developer.mozilla.org/en-US/docs/MDN/Writing_guidelines/Attrib_copyright_license) generally assigns documentation CC BY-SA 2.5 or later. Local wording is original. |
| [Chrome DevTools for agents](https://developer.chrome.com/docs/devtools/agents) | Reviewed as a separate runtime tool. The tooling supports browser inspection and tracing. No integration or trace run. |
| [Policybazaar](https://developer.chrome.com/blog/policybazaar-agentic-audit), [WeTV](https://developer.chrome.com/blog/wetv-agentic-performance-debugging), [note inc.](https://developer.chrome.com/blog/mwg-with-internal-component), [MetaMask](https://developer.chrome.com/blog/metamask-modern-web-guidance) | Inspected the linked case-study text for the type of intervention and outcomes. They report project-specific results in Chrome's publication and include other tools or practices. No public evidence reviewed isolates a general causal effect. Linked only. |
| Preview video, two embedded videos and the YouTube playlist | Deferred. They illustrate the release and DevTools workflow. The release prose, command descriptions and dashboard supply the evidence needed here. No demo or assistive-technology session was observed. Author profiles, contributor lists, installation logos and site navigation were outside the claim review. |

## Claims and dispositions

| Candidate | Evidence and limit | Local owner and decision |
| --- | --- | --- |
| Use browser compatibility to choose a native feature and decide whether to keep a fallback | **Supported.** The release and skill describe guide-level compatibility data. MDN confirms Baseline's browser set and exclusions, including webviews and older versions. The exact feature and the destination's support floor govern the decision. | **Adopt.** `web-app-design` already preferred native controls and had a narrower experimental-effect check. Extend that check to browser features with variable support and to fallback removal. Locate the project targets, verify the exact feature, and exercise the affected paths. This catches removing a fallback after checking only the development browser or a top-level API name. |
| Find legacy patterns automatically | **Supported for the documented subset.** Chrome reports static parser-backed rules for roughly one fifth of the guides. Results have context rubrics. The docs describe filtering intentional guards and lookalikes before proposing edits. The scanner does not supply runtime evidence. | **Gap.** `web-app-design` has source inspection and rendered checks, with no runnable browser-modernization scanner. For an authorized modernization trial, inspect a pinned package's inputs, file exclusions, writes and network behavior. Then scan a synthetic fixture with a real match, a guarded fallback and a lookalike. Require a repeatable rule and location for the match and contextual rejection of the other two. Keep the project browser tests as acceptance. |
| Retrieve a maintained guide for a precise web-platform task | **Supported as a documented capability.** Upstream search returns guide IDs and retrieval returns the guide and compatibility advice. Missing or irrelevant results and skipped lookup can still limit effectiveness. | **Gap.** `find-docs` routes to documentation and `web-app-design` ships an offline design-reference tool for briefs and contrast. Neither ships a maintained web-platform guide database. Trial a pinned lookup with one exact browser API task and one off-topic query before routing agents to it. Require relevant results, traceable compatibility information and a usable no-match path. |
| Pair source guidance with live browser and accessibility checks | **Supported.** The seed's DevTools examples address a distinct runtime layer. MDN distinguishes support data from usability and accessibility evidence. | **Retain.** `web-app-design` already requires rendered verification and `fit-surface` ships a browser collector for geometry and state. Keep the destination's runtime rig. This round found no need to add a tracing integration to the design skill. |
| Use Chrome's results to predict a catalog-wide lift or justify default installation | **Unsupported for that scope.** The dashboard uses paired tasks and browser assertions, excludes failed-to-grade pairs from pass rates, and covers only part of accessibility. Partner case studies bundle interventions. No independent, comparable catalog trial surfaced. | **Reject.** No measured local lift, default installation or general performance claim. |

## Applied change and proof

The [browser support check](../../skills/web-app-design/references/design-synthesis.md#browser-support-check)
now runs from the implementation step and the component adoption path. It keeps the existing GPU
input checks and extends coverage to the exact subfeature, supported versions and webviews,
and the behavior an existing fallback preserves. No new dependency or bundled tool. Maintenance
is a short procedure and two source links, with compatibility values looked up per task.
The README links the portable source note. The private source index links this report because
the public snapshot excludes research records.

- PASS: `git diff --check` and `sh scripts/verify.sh` (54 skills, zero catalog errors, bundled and maintainer suites passed).
- FAIL: Codex's optional `quick_validate.py` rejects the existing `compatibility` field. The catalog validator accepts it.
- Behavioral comparison, native selection, upstream CLI execution and a rendered browser trial
  were not run. The procedural change remains untested with a blind no-skill control. An
  explicit `$harden-skill web-app-design` round can compare a task where a native feature works
  in current Chromium but a declared older target still needs the fallback.
- The isolated changes are local and uncommitted.

## Process lessons and recheck

The release version and the manifest's version agree. The GitHub and registry views did not
establish the mapping to an immutable package source revision. Keep that as an open dependency
for a CLI trial. The provider's dashboard is reachable by its direct URL even when the short
link fails. Use its grading method and limits when interpreting claims. Recheck the exact
package, license and file/network behavior before trialing either command. Recheck local
guidance when a project changes its browser policy or a proposed feature changes.
