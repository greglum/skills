# Public release preparation

Internal release record. Excluded from source archives by `.gitattributes`.
Preparation is local. No remote rename, repository creation, visibility change, push,
website edit, deployment, message or launch is authorized by this record.

## Scope and release design

Initial assessment base: `43e3d53`, 44 committed skills and 343 tracked files. Main had 38 commits
on four calendar dates; all local refs held 74 commits at the initial secret scan.
One main commit contains Claude coauthor trailers and a Claude session URL; two use a
personal email. Gitleaks found no leaks in that initial history scan. These facts concern
that revision; they are not permanent privacy guarantees.

Current integrated base: `c1a8ee1` includes the completed thumbnail and modularity work,
with 45 skills. Local merge `500952d` carries it into this preparation branch.

A fresh public repository should start from a reviewed source snapshot. Keep the private
history as the development archive. Do not mirror-push or change the private repository's
visibility. Keep licenses, bundled provenance, executable modes and tests. A new public
history should then be ordinary, readable development history, not another recurring reset.

Greenfield decision: retain independent `skills/<name>/` bundles and the conflict-safe
installer. A new presentation would start with a visitor task and a small install. Implement
that navigation without introducing a shared runtime, plugin framework, provider router,
second catalog format, generated website, or renamed skill entry points.

## Audit and implemented dispositions

| Surface | Finding | Disposition |
| --- | --- | --- |
| Main history | Moderate volume, but personal metadata and agent session references | Preserve privately; export content into a fresh public repository |
| Reader entry point | Large full catalog and research diary obscure first use | Short task-first README; separate full catalog, first tasks and worked explanation |
| Internal research | Dated source reviews have value; cleanup and agent-process logs are not the product | Preserve in development; omit research and release planning from archives |
| Provenance | Source notes and required notices live inside bundles and at the root | Retain intact; remove one dependence on a private research filename |
| Skill layout | Validator passes all 44 bundles at base; installer selects by directory | Preserve names, packaging, invocation controls and all current skills |
| Retirement proposals | Existing dated proposals disagree with later decisions | Keep them out of public release packaging; publish current migration guidance |
| Installer | Old links into a private clone conflict with a new public clone | Document exact-link reconciliation; do not auto-delete or widen installer authority |
| Checks | README and hook omit JS; CI glob misses the hyphenated diagram suite | One shared verification script used by docs, CI and hook; include both JS name forms |
| Public doc links | Bundle-only validator misses links moved out of README or into omitted research | Add reader-guide link/anchor checks and a focused exported-guide regression |
| Existing global hook | README previously suggested replacing it | Preserve global hook policy; document manual verification and optional integration |
| Website | Current project content and router have existing owners; many unrelated dirty files | Prepare copy and integration brief; leave website source untouched |
| Public claims | No catalog-wide quality, speed, cost or native-selection benchmark | Publish evidence limits; omit ratings, productivity claims and unmeasured outcomes |

All 45 committed entry points were inventoried for size, invocation, references, bundled
tools and source-note locations. Every bundle passes the existing structural and local-link
rules. This pass does not claim a line-by-line security audit or fresh behavioral comparison
of every procedure. No skill was removed on the basis of low invocation evidence or length.
The earlier final consolidation record remains the private rationale for the three retired
names documented in `docs/migrations.md`.

License scope: preserve MIT and all third-party notices, including the adapted `to-spec`,
writing tell lists and animation values. No copied-source audit of every historical blob or
legal clearance is claimed. Existing notes acknowledge imperfect upstream revision pins for
some adaptations; do not convert those into exact provenance claims. Linked media, model
weights and services retain their own rights and terms.

## Naming decision

Observed October 27, 2026 through the primary repository pages:

- [Garry Tan's gstack](https://github.com/garrytan/gstack) is an established project using
  that exact name for an opinionated agent setup. Avoid confusion or an implied fork.
- [Lauren Tan's pstack](https://github.com/cursor/plugins/tree/main/pstack) is packaged as
  a Cursor plugin with skills, agents and automation. This toolkit has a different contract:
  portable independent bundles, supporting CLI tools and guides, without a shared runtime.

Greg rejected abstract surname compounds. On October 26, 2026 (HST) he chose
**`greglum/agent-toolkit`**, keeping the **Agent toolkit** title. A web check the same day
found that "agent toolkit" commonly names collections of skills, rules and plugins for coding
agents (AWS, eai-org, softaworks, Monte Carlo), which matches this repository; the older
framework sense (LangChain, NVIDIA NeMo, Composio) means callable tool libraries, which this
is not, so the README's first line keeps saying what the toolkit contains. The toolkit is a
separate brand from hikino.ai for now; a later transfer to the `hikino-ai` organization would
keep GitHub's redirects. The shortlist below is closed.

Bounded naming checks on October 27, 2026:

| Candidate | Primary evidence | Decision evidence |
| --- | --- | --- |
| GKit | [celados/gkit](https://github.com/celados/gkit) and [RPA GKit on PyPI](https://pypi.org/project/gkt/) | Existing developer/agent tooling uses the name; not original |
| GLStack | [glstack.com](https://glstack.com/) | Existing reporting software uses the exact name; not original |
| GStackKit | [Docker's gstack-kit](https://hub.docker.com/r/sbx/gstack-kit) | Existing kit for Garry Tan's skills uses the hyphenated equivalent; related-use confusion remains |

GitHub repository-name searches returned 213 matches for `gkit in:name`, three for
`glstack in:name` and zero for `gstackkit in:name`. These are search observations, not
proof of global originality or a reserved namespace. Exact search results can change.
Coexistence under `greglum/<name>` is a separate choice from claiming the name is unused.

When chosen, update the README clone command, extracted folder path, repository description,
website title and launch links together. Do not rename `skills/`, installed skill names or
harness metadata to match the repository brand. Search the final archive for the old clone
URL and for private-history commit links before publication.

## Local snapshot procedure

First integrate approved work and resolve the pending name. Recheck the current base and
preserve unrelated source and ignored assets. Run all gates on the final release commit.
These commands illustrate the local extraction; use fresh, empty paths:

```bash
git archive --format=tar --output="$archive_file" "$release_commit"
mkdir "$release_dir"
tar -xf "$archive_file" -C "$release_dir"
```

Git archive uses the committed `.gitattributes`. It exports tracked content from the chosen
revision, excludes the internal directories, preserves executable bits, and does not copy
`.git`. Working changes and untracked files are not included implicitly.
Archive exclusions do not hide data in a clone or protect a repository whose visibility changes.

Inspect the tar listing and extracted tree. Confirm no `.git`, internal directories, local
secrets, session URLs, private-history links, personal paths or unintended files. Confirm all
skill and root licenses, notices, examples, tools, tests, workflow and executable bits survive.
Run `sh scripts/verify.sh` and a Gitleaks directory scan from the extracted tree. Exercise the
installer only against temporary home directories. Review the final file list and public copy.

After approval of the target and publication, create a brand-new repository from the
extracted files. Set the intended GitHub noreply author before its initial commit. Keep
all configured hooks and gates. Do not use `--mirror`, push old refs/tags, or configure the
private repository as a public remote. Verify the new repository has one initial commit,
the intended visibility and no private refs. Enable the normal repository security/check
settings supported by the account. Verify hosted CI before presenting installation as ready.

Greg chose continued private development on October 27, 2026. The private repository owns
development and research; the public repository receives reviewed source snapshots through
one squash-merged PR per batch. Preserve both histories and import intentional public fixes
into the private owner before the next release. Follow the [routine sync](routine-sync.md);
do not mirror refs, reset public history or run a two-way synchronizer.

## Website handoff

Public copy: `docs/overview.md`; short card description: “Independent skills and small tools
for code review, debugging, web design, diagrams and films in Claude Code and Codex.”
This copy makes no claim about adoption, speed, model superiority or production readiness.

Corrected October 26, 2026: greglum.com already has How I Build (`/how-i-build`) and Learn,
including `/learn/skills`, which lists every skill and links each one to this repository.
The site's `AGENTS.md` permits linking the public skills repository (Greg, 2026-10-23). The
website change is a catalog resync and a repository-field swap to `greglum/agent-toolkit`
(`apps/portfolio/src/content/skills.json`, `scripts/learn/sync-skills.mjs`), not a new
project page. The README links only to the website homepage.
Use the existing project-list owner, lazy route pattern, page header, design tokens and
architecture-flow component. The page should provide a useful worked explanation on its own:
question, source evidence, authored model, renderer, inspection and export. Use the synthetic
diagram example or verified neutral fixtures; never private application source or session captures.

Add discovery through the existing Projects list and one relevant internal reference from
About or the colophon. Preserve existing projects, routes, focus and privacy rules. Do not
republish the private content strategy, this release brief, internal research or historical
agent reports into site assets, metadata or downloads. The website has unrelated dirty work;
use a separate task worktree and re-read its current instructions before implementation.

Website completion needs the selected name and allowed public destination, useful project
copy, accurate share metadata, integrated route/discovery checks, responsive DOM measures,
keyboard/focus and axe checks under the site's existing UX rig, privacy scan, source gates,
then separately authorized merge/deploy and live verification. No film, thumbnail campaign,
paid generator, account connection or analytics project is needed for this release.

## Remaining release gates

- Done: public name `greglum/agent-toolkit`; README clone URL and folder updated.
- The formerly pending thumbnail and modularity changes are now merged at `c1a8ee1`
  and integrated here. Recheck for later main changes before selecting the final snapshot.
- Recheck live repository visibility and current remote revision at launch. GitHub CLI access succeeded after a read-only network escalation: the repository is
  private at the earlier observation. Local main has since advanced to `c1a8ee1`; recheck
  remote state at launch.
- Inspect the exact extracted final snapshot; rerun invalidated proof after integration.
- Done: Greg approved creating the public repository (2026-10-26); the website already permits the link.
- Run hosted CI, website implementation/UX gates, then publication and live checks.

A local passing candidate is reviewable preparation, not a launched public project.

## Preparation evidence

Initial 44-skill preparation evidence (superseded by the final 45-skill receipt):

- PASS: all 44 skill bundles and the public reader-guide links.
- PASS: 125 Python tests and six JavaScript tests through the shared verification command.
- PASS: workflow syntax, whitespace check and staged Gitleaks scan.
- PASS: the unchanged diagram example in real Chrome, offline: interaction, comparison,
  keyboard/focus, actual SVG/PNG downloads, text/stroke contrast, narrow/wide geometry,
  no-script fallback and inert hostile input. No page errors or HTTP requests.
- UNAVAILABLE: axe-core was not installed in the inspected runtime/package locations.
  The browser check explicitly reports that automated accessibility dimension as unavailable.
- NOT RUN: native automatic-selection matrix, every skill's behavioral evaluation, real
  media/provider integrations, hosted CI, public migration and website implementation/deploy.

The snapshot manifest, installer-isolation checks, archive test logs and browser receipts
are retained in this task's private local evidence folder. Archive inspection must pass
before treating the candidate as reviewable; publication remains a separate finish.

## Current documentation curation

Three task workers handled reader docs, supporting docs and independent migration review.
The parent owns integration and the final extracted-snapshot checks. Public docs now center
on clone/install/use/contribute workflows. Current source credits stay inside bundles;
research and release diaries remain excluded from the public snapshot. The README includes
a homepage link to GregLum.com, verified with HTTP 200, without inventing a live skills route.

The independent packaging review at `500952d` retained all 45 skills and four root/bundle
license-notice files, with no internal directories, Git metadata or private-history self-links.
Its reader-directory and stale historical-authoring concerns were assigned back to their
owners and corrected. Final tests and the archive receipt must cover the committed edit.
