# Google Agent Skills

November 14, 2026. Focused review and local harvest. The reviewing session chose
the sample and the edits. Checkout `research/google-skills-20261114` in an
isolated local clone, based on `7c0e000e540ee06ae39aee80e18dde8d931e8553`.
The primary checkout and research clone were clean at intake.

## Coverage and rights

The [seed directory](https://github.com/google/skills/tree/main/skills) is a
catalog listing. The web listing was cached and the sandboxed Git request could
not resolve GitHub. GitHub's connector supplied the latest observed commit,
[e3c591a](https://github.com/google/skills/commit/e3c591afe426ea585e4c21799e5199d6d47cd1be),
dated November 14, 2026, 15:30 UTC. The review read the pinned
[README](https://github.com/google/skills/blob/e3c591afe426ea585e4c21799e5199d6d47cd1be/README.md),
[generated index](https://github.com/google/skills/blob/e3c591afe426ea585e4c21799e5199d6d47cd1be/index.json),
[contribution policy](https://github.com/google/skills/blob/e3c591afe426ea585e4c21799e5199d6d47cd1be/CONTRIBUTING.md)
and [Apache-2.0 license](https://github.com/google/skills/blob/e3c591afe426ea585e4c21799e5199d6d47cd1be/LICENSE).
No upstream text, scripts, prompts or configuration were copied into local skills.

| Directory lead | Inspected | Deferred |
| --- | --- | --- |
| Developers, 3 indexed entries | Skill Finder and Developer Knowledge skill bodies, four Developer Knowledge references, and the Google Cloud Developer plugin README and MCP manifest | Rust migration, which had no bearing on the selected workflows |
| Cloud, 176 indexed entries | IAM Policy Simulator skill, attribution reference and Python analyzer. BigQuery Asset Impact Analysis skill, attribution and MCP references. Official simulator and lineage contracts | Other Cloud bodies, scripts and recipes, including deployment, billing, GKE, SecOps and Ads integrations, pending a specific project need |
| Ads (14), analytics (2), identity (2), platform devices (1) | Inventory of pinned index names and entrypoints | Skill bodies and integrations. No matching work was in scope |
| README links outside the directory | Agent Skills discovery guidance and the Google Cloud Developer plugin path. Read the pinned submodule inventory to identify separate plugin repositories | Cloud Storage extensions, ADK, Android, Dart, Firestore, Flutter, Maps and other plugin repositories. They are separate maintenance and licensing scopes. Installer instructions and contribution links were indexed as navigation |

The index contained 198 entries. The count is for the pinned index. It does
not certify that the index exhausts the tree or that its README lists the same
set. Indexed entrypoints name mutable `main`; the selected source files were
read by SHA. No upstream code was executed. Official web references are living
pages observed November 14 and were used as evidence about the product contracts.

## Source registry

| Author or maintainer | Source and use | Recheck |
| --- | --- | --- |
| Google Agent Skills contributors | Pinned catalog, plugin and four selected bundles below. Apache-2.0 at repository root | A target project needs a skill or the pinned source changes materially |
| Google Developers and Google Cloud documentation | Developer Knowledge tools, replay result schema and limitations, and Knowledge Catalog lineage coverage | A service contract, supported source, permission or tool changes |
| AWS IAM documentation | Independently corroborates that simulator coverage can differ from live evaluation, for a different policy engine | Target policy engine changes |
| Agent Skills specification project | Client implementation guide on discovery and selective loading. No performance claim or text imported | A harness needs external on-demand discovery |

## Capability comparison and decisions

| Disposition and outcome | Upstream mechanism and evidence | Local coverage and decision |
| --- | --- | --- |
| **Adopt** optional Google documentation retrieval | [Developer Knowledge 1.0.2](https://github.com/google/skills/tree/e3c591afe426ea585e4c21799e5199d6d47cd1be/skills/developers/retrieving-developer-knowledge) guides use of a real remote search and Markdown retrieval service, with its own REST and authentication path. The [official guide](https://developers.google.com/knowledge/mcp#server-capabilities) confirms the search and full-page methods. Context7 resolution found no exact match for the service. Google product docs may cover a different version from the project. | `find-docs` already routes to installed source, Context7 and the web. Added a bounded route for an existing authorized Google connection when Context7 leaves a question open. Empty, failed or version-inapplicable results proceed to official web sources. The skill supplies routing instructions. It relies on a connected service for actual retrieval. |
| **Adopt** coverage checks for security simulations | [IAM Policy Simulator 1.0.2](https://github.com/google/skills/tree/e3c591afe426ea585e4c21799e5199d6d47cd1be/skills/cloud/iam-helper-for-policy-simulator) guides a real historical replay against proposed IAM allow policy. [Google's docs](https://docs.cloud.google.com/policy-intelligence/docs/iam-simulator-overview#policy-simulator-results) distinguish successful changes, uncertain results, replay errors and unsupported cases. [AWS](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html) independently documents differences between simulation and live enforcement in its own system. | `security-audit` provides a coverage ledger and a SARIF reader. Its infrastructure lane now bounds simulator evidence by revision, tested inputs, errors and uncovered cases, with targeted tests for critical gaps. It supplies no IAM simulator or IAM-specific parser. Use the platform's simulator for an authorized project that needs real replay. |
| **Reject** the bundled analyzer as an apply gate | The [Python analyzer](https://github.com/google/skills/blob/e3c591afe426ea585e4c21799e5199d6d47cd1be/skills/cloud/iam-helper-for-policy-simulator/scripts/analyze_simulation.py) defaults unrecognized object envelopes to an empty collection and counts two revocation values. The [ReplayResult contract](https://docs.cloud.google.com/policy-intelligence/docs/reference/policysimulator/rest/v1/projects.locations.replays.results) allows a per-row error in place of a diff. An error-only row or an unknown envelope can therefore reach zero revocations by source inspection. The skill calls zero safe. It also tells the operator to enable the API if prompted and uses shared temporary filenames. | No adoption of the analyzer, fixed paths or enablement instruction. A future parser belongs with a project that uses the simulator and can supply sanitized output for the exact CLI/API version. Acceptance must distinguish a complete empty diff from replay errors, unknown statuses, missing scope and schema drift. |
| **Retain** human navigation and local skill discovery | [Skill Finder 1.1.0](https://github.com/google/skills/blob/e3c591afe426ea585e4c21799e5199d6d47cd1be/skills/developers/finding-google-skills/SKILL.md) uses a generated index and fetches a small shortlist. The independent [Agent Skills client guide](https://github.com/agentskills/agentskills/blob/main/docs/client-implementation/adding-skills-support.mdx#the-core-principle-progressive-disclosure) describes loading metadata before full instructions and resources. Neither source establishes comparative selection quality for our catalog. | `docs/catalog.md`, `docs/workflows.md`, and `scripts/install.py --dry-run --only` already provide a checked local catalog and selective setup. The checked-in workflow map and descriptions give the existing harness enough routing information. No shortlist service is implemented locally. |
| **Reject** automatic execution of skills fetched from mutable entrypoints | The Finder follows new skill instructions after parsing the public index. Transport verification and JSON structure checks establish neither a revision nor authority for the downloaded instructions. The [plugin manifest](https://github.com/google/skills/blob/e3c591afe426ea585e4c21799e5199d6d47cd1be/plugins/cloud/google-cloud-developer/.mcp.json) also configures a credentialed remote service. | Keep discovery as source review or deliberate installation. The observed catalog size did not establish a need for another trust or distribution mechanism in this repo. |
| **Gap** live downstream BigQuery impact | [Asset Impact Analysis 1.0.2](https://github.com/google/skills/tree/e3c591afe426ea585e4c21799e5199d6d47cd1be/skills/cloud/datalineage-bigquery-asset-impact-analysis) uses a real [Data Lineage MCP](https://docs.cloud.google.com/knowledge-catalog/docs/use-lineage-mcp) to retrieve recorded downstream relationships. Its instruction infers no dependencies from an empty result. [Product limitations](https://docs.cloud.google.com/knowledge-catalog/docs/about-data-lineage#data-lineage-limitations) and [troubleshooting](https://docs.cloud.google.com/knowledge-catalog/docs/troubleshooting-lineage) document retention, access, recording and ingestion gaps. | No catalog skill queries live BigQuery lineage. `reconcile-metric` traces a disputed value upstream and is a different job. The next useful step belongs to a BigQuery project with an authorized lineage connection and known dataset. Trial with a seeded table-to-view dependency and an inaccessible or unrecorded dependency. Require direct and indirect paths, queried projects and regions, depth limits and an explicit coverage gap for missing evidence. A trial depends on a real project owner and connection. |

## Applied changes

- `find-docs/SKILL.md` uses the already connected Google search and retrieves full
  documentation only when needed to resolve the question. It asks the agent to
  check retrieval failures and version applicability before using the result.
- `security-audit/references/coverage.md` records policy simulation inputs and
  blind spots before accepting a zero count. It requires coverage evidence before
  relying on the simulator to assess a policy change. Source credit is in
  `security-audit/references/sources.md`.

Both changes are original procedural refinements with no new runtime dependency.
A fresh catalog would keep the same split between documentation retrieval and
security evidence.

## Validation and recheck

Focused source walkthrough covered a Google lookup with no exact Context7 match,
then checked the official Google documentation path. Reviewed the IAM helper's
control flow against an error-only result in the published schema and an
unrecognized JSON envelope. This was static reasoning. No Google service calls
with credentials, provider-backed blind comparison, native selection check or
live IAM or lineage tests were run during intake. A blind comparison would give both runs the
same material version mismatch and replay artifact without revealing the expected
outcome. Use the explicit `harden-skill` workflow for that comparison.

The cached tree was useful for navigation, while the pinned JSON provided the
inventory. Using the pinned index also corrected an initial wrong simulator
folder name. Reading the analyzer alongside the product contract exposed the
false assurance that the instruction file alone could have obscured. Recheck
the reviewed defects if Google changes the skill or once a project needs to
rely on either service. The other catalog entries remain unreviewed at body level.

## Check record

- PASS catalog checker on the changed checkout, 55 skills and zero errors.
- PASS whitespace check.
- FAIL optional skill-creator quick validation on both skills. Its accepted field
  list excludes the existing `compatibility` field. The repository checker accepts
  that metadata. The field is preserved under this catalog's authoring contract.
- PASS full `sh scripts/verify.sh`, exit 0. The suite includes bundled Python and
  Node tools and maintainer checks. Its public-export test verifies committed HEAD,
  so that subcheck covers the base snapshot. The top-level run covers the edited
  working tree. The full log is in the task scratch area.
- PASS two supplied-skill simulations in fresh Codex subagent contexts during the
  authorized review. The documentation case included a current-version mismatch
  and, separately, a permission-error payload. The agent selected the versioned
  official reference and treated the error as a failed lookup. The security case
  included zero counted revocations, an error-only replay row and a workload
  period longer than the replay window. The agent reported the unresolved coverage,
  requested targeted tests and preserved the live-action boundary. Inputs were
  synthetic recorded responses. The author reviewed the outputs. These trials
  exercised decision-making with supplied responses and performed no service calls.
  Agents inherited the session's model and settings. No independent model identifier
  was recorded.
- NOT RUN blind no-skill comparison, native selection or live service validation.
  Comparative benefit remains unmeasured. Run `harden-skill` explicitly for a
  controlled comparison.
- Delivery authorized on November 14 after the first assessment. Required commit
  hooks, secret scans, post-push local CI and guarded merge are the delivery gates.
  Their final receipts belong to the PR and external task record.

## Inherited queue and process lessons

The previous motion round's unrun playback, campaign renderer trial and upstream
version rechecks belong to their existing owners and remain outside this focused
Google review. No catalog-wide lanes were started. One parent performed intake,
comparison and self-review. The delivery review then used three independent
reviewers for standards, task requirements and source/license/privacy claims.

The connector avoided a shell network escalation and provided immutable file
reads. A wrong guessed path was corrected from the generated index. The optional
metadata validator and repository checker have different supported fields. This
single observation remains in the report. No recurring process lesson was
established for changing the skill-research procedure.

## Not done and recheck triggers

Totals are two adopts, one retain, one gap and two rejects. The existing
`find-docs`, `security-audit`, `reconcile-metric`, catalog, workflow map and
installer boundaries were checked before assigning ownership. Live service
behavior and comparative skill benefit remain unverified. The BigQuery gap needs
an authorized target project and lineage connection before a complete trial can
be built. Deferred seed branches need rechecking when a project uses those
products. The reviewed changes are prepared on the isolated research branch for
delivery to private main.

## Delivery refinement

Independent standards and source reviewers asked for intended-effect wording in
the applied-change description. The task reviewer asked for bounded execution
trials. Both refinements are reflected above, and the reviewers found no remaining
blocker in the final skill and report changes.

The repository's optional pre-commit hook failed existing fixture tests during
the delivery commit. Git's repository-local environment reached the temporary
repositories used by the worktree tests. The hook now clears variables listed
by `git rev-parse --local-env-vars` within the validation subprocess. The staged
secret scan runs afterward with the original index context. Independent review
found no blocker in this narrow repair. The repaired hook completed the full
suite and staged secret scan successfully, and the repair is a separate commit.
The final post-push delivery gate also validates the exported committed snapshot.
