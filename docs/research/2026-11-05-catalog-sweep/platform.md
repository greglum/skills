# Authoring, platform and remaining owners

Observed November 5, 2026 at `93f4db64328fd1e14102656e067ae0be7a4889c7`.
Original synthesis. Reuse rights for living documentation were unassessed.

| Owner and local evidence | Primary source and observed contract | Disposition |
| --- | --- | --- |
| acp, steps 1 through 4 and staging reference | [Git push manual](https://git-scm.com/docs/git-push), refspec and fast-forward rules. Local explicit destination, exact outgoing commits, staged-content ownership and remote verification match these mechanics. | Retain. No new commit wrapper or default remote. |
| deslop, procedure and lint.sh | [Vale CLI and exit codes](https://docs.vale.sh/topics/cli) distinguishes alerts, input and configuration; [Vale package sources](https://github.com/vale-cli/packages) confirms sync downloads styles. The entrypoint already treats a cold setup as a network action, preserves protected language and has direct-review fallback. | Retain. No new word list or requirement to install Vale. |
| find-docs, steps 2 through 5 | [Context7 MCP client docs](https://context7.com/docs/resources/all-clients), exact version ID and resolve before query. The new upgrade-guide preview has a different job from confirming an installed API. | Retain the exact-version and primary-source fallback. No untested preview API added. |
| harden-skill, steps 3 through 7, evaluation and receipt references | [Anthropic skill-creator evaluation](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills) distinguishes comparisons and trigger tuning. [NVIDIA SkillEvaluator](https://docs.nvidia.com/skills/skillevaluator), Tiers 1 through 3, documents static gates, overlap scoring and live runner/sandbox dependencies. | Retain independent paired trials and observable invocation. NVIDIA's documented runner is broader than our offline receipt importer. A trial would need a selected public fixture, runner and data scope. No general evaluation system adopted. |
| loop-engineering, Freeze the contract and harness-trials reference | [Kalibera and Jones, 2013, §2](https://kar.kent.ac.uk/33611/45/p63-kaliber.pdf), hierarchical measurement variation and experiment design. Copyrighted paper. Existing guidance covers matched inputs, drift, variation and fresh confirmation. | Retain. No automatic statistical tool or scheduler. |
| skill-research, step 6 and report reference | [Agent Skills specification, progressive disclosure](https://agentskills.io/specification#progressive-disclosure) keeps supporting details in the bundle. The repository's public export omits private research. November 4 release cleanup and the Caldo worktree both had to remove an export-dangling README link. | Adopt a shipped README target, with private report links in the private source index. |
| social-research, lift input and scoring | [YouTube content performance](https://support.google.com/youtube/answer/12220281) distinguishes Shorts views and engaged views. Later observations of a cumulative count cannot supply an earlier fixed window. | Adopt distinct names for changed counting rules and explicit handling of late cumulative observations. The offline scorer cannot infer a mislabeled CSV input. |

## Platform and source choices

- [Claude Code skills](https://code.claude.com/docs/en/skills) documents
  `disable-model-invocation`, supporting files, and multiple loading locations. The catalog's
  Claude policy and name-collision guidance still apply.
- [Codex skill metadata](https://developers.openai.com/codex/skills) documents
  `policy.allow_implicit_invocation: false` with explicit invocation available. Keep both
  harness controls and portable references. Docs establish contracts, with no native trace.
- The [open format](https://agentskills.io/specification) documents `compatibility` and
  progressive disclosure. Local validator behavior matches the catalog's intended metadata
  and references. No field or install-path change was selected.
- The new-source lane started with [Caldo](../2026-11-05-untangle-codebase.md), then checked
  the vendor evaluation alternatives above and current domain sources in the other lanes.
  NVIDIA is a documentation-only capability lead. Its source, terms, and runtime were not
  inspected deeply enough for adaptation or a comparative result.
