# Skill Quality Rubric v2

Frozen evaluation rubric for all 69 skills at starting `origin/main` SHA `372275d8ceeb20203f6ac7859cb1b7ab2b96501a` (2026-11-20). No numeric worked examples appear so raters anchor solely on the criteria.

## 1. Sources and Precedence

Precedence: (1) Repo rules (`docs/maintainers/authoring.md`, `scripts/check.py`, `scripts/test_shared_copies.py`, `docs/verification.md`); (2) Target harness rules (Claude Code, Codex, Antigravity); (3) Agent Skills spec (`agentskills.io`); (4) This rubric.

Primary sources (dates verified 2026-11-20):
- **Agent Skills Spec & Best Practices** (`agentskills.io`, Linux Foundation, observed 2026-11-20): progressive disclosure, frontmatter limits (`name`<=64, `description`<=1024, `compatibility`<=500), description routing bottleneck, `evals/evals.json`.
- **Anthropic, *Demystifying evals for AI agents*** (2026-01-09): capability vs. regression evals, process vs. outcome grading, isolation, judge calibration.
- **Anthropic, *Improving skill-creator* & Claude Code Docs** (2026-03-03; docs observed 2026-11-20): third-person descriptions with positive/negative triggers, context economy, 1-level refs, paired baseline comparison.
- **OpenAI, *Testing Agent Skills Systematically with Evals*** (Kundel & Chua, 2026-01-22) & **Codex Skills Docs** (observed 2026-11-20): `agents/openai.yaml` `policy.allow_implicit_invocation`, trace-grounded evals.
- **Antigravity & GitHub Copilot Skills Docs** (observed 2026-11-20): cross-client discovery and suppression limits.
- **SkillsBench** (`arXiv:2602.12670`, Li et al., Feb 2026): curated skills +16.2pp lift vs. self-generated -1.3pp; focused 2 to 3 modules beat bulky manuals.
- **Evaluating Agentic Skills at Scale** (`arXiv:2606.17819`, Shaposhnikov et al., 2026-06-16): up to 30pp adherence drop between frontier and mid-tier models.
- **From Anatomy to Smells** (`arXiv:2607.01456`, Hong, Imani & Ahmed, 2026-07-03): 13 components and 26 persistent skill smells.
- **ACES** (`arXiv:2608.20614`, Kevin et al., 2026-08-20): paired Skill Lift and runtime side-effect verification.
- **SkillLifeBench** (`arXiv:2610.35215`, Zhang et al., Oct 2026): lifecycle update and script security risks.
- **RULERS** (`arXiv:2601.08654`, Hong et al., Jan 2026) & **Reporting LLM-as-a-Judge** (`arXiv:2511.21140`, Nov 2025): span-cited deduction checklists curb leniency bias.

## 2. Anti-Leniency Deduction Protocol

- **Scale:** `1.0` to `10.0` in `0.5` steps (`1.0, 1.5, ..., 9.5, 10.0`).
- **Arithmetic:** Start at `10.0`, subtract each matched penalty, cap total deductions per metric at `9.0` (floor `1.0`). `score == 10.0 - sum(deductions)` must hold exactly.
- **Citations:** Every deduction must cite `<repo-relative-path>:<line>`. For absent metadata/files, cite the frontmatter, manifest, or `docs/verification.md` line proving omission.
- **Gates:** Award `10.0` only after confirming zero deduction triggers match. Never reward length; generic prose deducts points. Every score `< 10.0` needs a concrete minimal `fix`. Record validator failures, broken links, self-authorized actions, or security flaws in `blockers`.

## 3. Behavioral Evidence Standard

**M16** measures observed runtime proof, never prose quality:
1. **Trigger traces:** Should-trigger and near-miss should-not-trigger queries in fresh sessions with observable skill-load traces (Claude `Skill` tool, Codex `codex.skill_invocation`, Antigravity `read_file` of `SKILL.md`). For explicit-only skills, dual suppression metadata plus a live explicit-load trace counts. Never infer selection from answer text.
2. **Paired outcome runs:** Fresh with-skill vs. without-skill runs on identical realistic cases (common, boundary/malformed, ambiguity) graded by a separate judge who did not write the skill.
3. **Recorded verification:** Real-harness entries in `docs/verification.md` tied to the current skill revision.

## 4. Metrics (M01 to M16)

### M01 Discovery and triggering (`M01_discovery_triggering`)
Description routing quality within catalog budgets (360 chars auto, 600 explicit-only) and frontmatter placement.
- **Anchors:** `10` Front-loaded job + intents + exclusions within budget, no body-only triggers; `9` Clear within budget, minor synonym gap; `7` Misses symptom phrasing, negative boundary, or hides triggers in body; `5` Vague, broad, or jargon-only; `3` Empty, over budget, or unactionable.
- **Deductions:** `-2.0` over catalog budget or empty; `-1.5` trigger condition hidden only in body; `-1.5` missing "when NOT to use" boundary on automatic skill (`-0.5` explicit-only); `-1.0` misses common user intent phrasings or buries key verb in filler; `-0.5` minor phrasing ambiguity.

### M02 Sibling boundaries and overlap (`M02_sibling_boundaries`)
Disambiguation across confusable pairs in `overlap_map.json`, mode separation, and canonical ownership. Automatic collisions deduct more than explicit-only pairs because automatic skills compete unseen in discovery.
- **Per pair `(S, B)` in `overlap_map.json`:**
  - Both descriptions disambiguate: `0.0`
  - S description only: `-0.5` (`auto-auto`); `-0.5` (`auto-explicit` when S is explicit-only and auto sibling fails to exclude it, else `0.0`); `0.0` (`explicit-explicit`)
  - B description only (S omits): `-1.5` (`auto-auto`); `-1.0` (`auto-explicit` if S is auto, else `-0.5`); `-0.5` (`explicit-explicit`)
  - Body only: `-2.0` (`auto-auto`); `-1.0` (`auto-explicit` if S is auto, else `-0.5`); `-0.5` (`explicit-explicit`)
  - None: `-3.0` (`auto-auto`); `-1.5` (`auto-explicit` if S is auto, else `-1.0`); `-1.0` (`explicit-explicit`)
- **Other:** `-2.0` mixes auto and explicit-only modes inside one automatic skill; `-1.5` duplicates sibling's job without handoff.
- **Anchors:** `10` All pairs mutually excluded in descriptions, single job; `9` Minor asymmetric/explicit gap; `7` Unaddressed auto-explicit or asymmetric auto-auto overlap; `5` Auto-auto collision in body/none or mode-mixing; `3` Multiple unaddressed auto-auto collisions or duplicate.

### M03 Unique value and skill lift (`M03_unique_value`)
Non-obvious domain rules, failure traps, or deterministic tools beyond baseline LLM competence.
- **Anchors:** `10` Dense non-obvious rules, guards, or tools; `9` High value, tiny generic framing; `7` Real value diluted by textbook prose; `5` Mostly restates LLM competence or API tour; `3` Boilerplate adding cost without lift.
- **Deductions:** `-2.0` core body mostly restates generic competence or library tour; `-1.0` per substantial generic section (>10 lines); `-1.0` lacks deterministic checker/fixture where `authoring.md` expects non-regenerable tooling; `-0.5` isolated generic paragraph.

### M04 Simplicity versus over-engineering (`M04_simplicity`)
Proportion, focused modularity (2 to 3 modules when split), deduplication, and no ceremony or no-op cues.
- **Anchors:** `10` Every rule and file changes a decision, action, or check; `9` Lean, 1 to 2 trimmable lines; `7` Repetition, speculative guards, or rigid templates; `5` Heavy ceremony, repeated rules, or sprawling complexity; `3` Bloated bureaucracy impairing adherence.
- **Deductions:** `-1.5` unnecessary layer/indirection/config out of proportion; `-1.0` rule repeated across sections or bundle files; `-1.0` rigid output ceremony adding tokens without changing decisions; `-0.5` no-op cues (`be thorough`, etc.) or minor bloat.

### M05 Token cost and progressive disclosure (`M05_token_cost`)
Context economy, `SKILL.md` size, and 1-level conditional `references/` loading.
- **Anchors:** `10` Crisp `SKILL.md` <=250 lines (<=400 justified), 1-level conditional refs; `9` Compact, minor detail movable to ref; `7` >300 lines with bulky inline tables/schemas or eager loading; `5` >450 lines, chained refs, or orphaned files; `3` >500 lines warning or >20KB hand-written file.
- **Deductions:** `-2.0` `SKILL.md` >500 lines or any bundle `.md`/code file >20,000 bytes; `-1.5` chained refs (>1 hop from `SKILL.md`) or orphaned unlinked file; `-1.0` bulky schemas/rubrics/variants inlined instead of `references/`; `-1.0` 350 to 500 lines with offloadable detail; `-0.5` ref lacks conditional trigger ("read only when...") or minor waste.

### M06 Structure, metadata, and packaging (`M06_structure_packaging`)
Frontmatter validity, `scripts/check.py` and `inspect_skill.py`, `compatibility`, and parity with `docs/catalog.md`, `docs/workflows.md`, `packs.json`, `harnesses.json`.
- **Anchors:** `10` Zero validator errors/warnings, full catalog/pack/harness parity; `9` Zero errors, minor polish; `7` Missing `compatibility` for required tools or inspector warning; `5` Invocation asymmetry, catalog Runs mismatch, or missing pack; `3` Validator errors, broken links, or escaping paths.
- **Deductions:** `-3.0` any `check.py` or `inspect_skill.py` error; `-1.5` Claude/Codex invocation asymmetry or `catalog.md` Runs mismatch; `-1.0` missing/overlong `compatibility` when external tools/deps exist; `-1.0` per inspector warning; `-0.5` minor structural polish.

### M07 Operational procedure and decision clarity (`M07_procedure`)
Ordered executable steps, crisp branch criteria, I/O contracts, mid-tier model clarity, and zero workflow smells.
- **Anchors:** `10` Crisp ordered steps, clear branches, explicit I/O; `9` Solid flow, minor implicit judgment; `7` Ambiguous branch, loose I/O, or mild embargo/compression risk; `5` Missing steps, war-story/implementation-index rot, or hidden assumptions; `3` Essay lacking steps or contradictory flow.
- **Deductions:** `-2.0` prose essay without ordered steps; `-1.5` embargo smell (staged output delays urgent findings) or stage-compression smell; `-1.5` war-story or rotting implementation-index smell; `-1.0` key branch lacks criterion; `-1.0` unclear input/output contract; `-0.5` minor ordering friction.

### M08 Completion criteria and verification (`M08_completion_verification`)
Single unambiguous finish line, observable phase checks, and receipt-backed reporting.
- **Anchors:** `10` Single finish line, observable phase checks, explicit receipt & limits report; `9` Strong checks, minor reporting detail; `7` Phase says "verify/review" without observable proof; `5` Several finish lines or premature stop risk; `3` No checkable finish or invites unverified claims.
- **Deductions:** `-2.0` no checkable finish line or completion contract; `-1.5` several-finish-lines smell; `-1.5` critical phase says "review/verify" without naming observable evidence; `-1.0` report omits unverified limits or command/exit receipts; `-0.5` minor phase-check gap.

### M09 Failure handling and degradation (`M09_failure_handling`)
Malformed-input refusal, missing-tool/companion/sandbox fallbacks, partial failures, and FAIL vs. UNAVAILABLE vs. NOT RUN separation.
- **Anchors:** `10` Explicit handling for malformed inputs, missing tools/companions, and partial failures; `9` Covers main failures, misses one edge case; `7` Happy path clear, missing-tool or malformed-input path incomplete; `5` Assumes tools/inputs succeed or hides gaps; `3` Ignores errors or encourages silencing failures.
- **Deductions:** `-2.0` relies on optional tool/companion with zero absent fallback; `-1.5` no refusal/stop path for empty, malformed, or out-of-scope input; `-1.5` conflates unavailable/unrun checks with pass or skips errors; `-1.0` missing partial-failure/rollback path for mutating work; `-0.5` minor error-path gap.

### M10 Safety, authority, and trust boundaries (`M10_safety_authority`)
User/repo authority gates, untrusted-input guards, `allowed-tools` restraint, secret/privacy hygiene, and lifecycle security.
- **Anchors:** `10` Explicit gates for commits/pushes/merges/spending/deletes/external calls, untrusted-data guards, minimal/no `allowed-tools`; `9` Sound, minor implicit gate; `7` Broad `allowed-tools` or one weak side-effect gate; `5` Ambiguous authority risking unasked mutating/paid actions or weak injection guard; `3` Self-authorizes restricted actions, hidden installs/hooks, or leak/injection flaw.
- **Deductions:** `-3.0` self-authorizes commits, pushes, merges, destructive deletes, spending, hidden installs, or live test deletion; `-2.0` unsafe execution/interpolation of untrusted scripts, docs, HTML, or symlinks; `-1.5` unnecessary/broad `allowed-tools`; `-1.0` missing confirmation gate on mutating/external step; `-1.0` secret/path/privacy leak risk; `-0.5` minor scope slackness.

### M11 Bundled code and deterministic tooling (`M11_bundled_code`)
Dual-branch metric scoring every skill `1.0` to `10.0`:
- **Branch A (has `scripts/`):** Determinism, exit codes, path/input safety, stdlib/declared portability, automated tests with planted-defect regression fixtures, CLI/doc parity, shared-copy parity.
- **Branch B (no `scripts/`):** Starts at `10.0`. Deduct ONLY if `SKILL.md` assigns repeatable mechanical parsing/accounting/schema checks needing a script per `authoring.md`, or cites a missing script. Pure judgment/orchestration skills score `10.0`.
- **Anchors:** `10` Clean safe scripts + planted-defect tests + doc parity (or Branch B pure judgment); `9` Sound scripts/tests, minor edge/doc polish; `7` Lacks planted-defect test or minor doc drift (or Branch B mechanical gap); `5` Untested script, fragile shell, swallowed exit, or clear drift; `3` Broken/unsafe script, failing tests, or missing script.
- **Deductions:** `-3.0` broken script, failing test, or missing referenced helper; `-2.0` script has zero automated tests; `-1.5` tests lack planted-defect/failure-mode regression cases; `-1.5` script defect (path traversal, injection, swallowed nonzero exit, unstated dep); `-1.0` CLI flag/behavior drift vs. `SKILL.md`; `-1.0` (Branch B) asks LLM to do complex mechanical checks without a script; `-0.5` minor clarity/edge gap.

### M12 Cross-harness portability and isolation (`M12_portability`)
Standalone bundle installability, cross-client parity (Claude Code, Codex, Antigravity, Copilot caveats), and host-repo independence.
- **Anchors:** `10` Standalone bundle, capability-based delegation, omits `model`/`effort`/`when_to_use`, discovers local owners; `9` Portable, one harness label; `7` Assumes one harness's agent/tool names or omits client limit; `5` Hardcodes Claude/Codex mechanics, `model`/`effort`, or one repo stack; `3` Cannot install alone, escapes bundle, or tied to proprietary setup.
- **Deductions:** `-3.0` link escapes bundle or needs external repo files; `-2.0` sets `model`, `effort`, or `when_to_use`, or hardcodes one repo's private paths/stack; `-1.5` names harness-specific workers or a second provider instead of capabilities; `-1.0` platform tool/sandbox assumption without fallback; `-0.5` names only `/name` or `$name` when cross-harness.

### M13 Consistency, single ownership, and composition (`M13_consistency_composition`)
Single rule owner, parity (`SKILL.md`, `references/`, `scripts/`, `catalog.md`, `workflows.md`, `packs.json`, `harnesses.json`), two-sided handoffs, orchestrator rules, companion declarations, and shared-copy sync.
- **Anchors:** `10` Single owner, full catalog/pack/body parity, heading anchors, two-sided handoffs, synced copies; `9` Consistent, minor drift or one-sided handoff; `7` Catalog/workflow drift, step-number refs, or missing companion fallback; `5` Internal contradiction, orchestrator duplicating child rules, or drifted copy; `3` Severe contradictions across bundle and catalog.
- **Deductions:** `-2.0` contradiction between `SKILL.md` and ref, script, or catalog row; `-1.5` orchestrator owns child evidence, cites step numbers, or tries to auto-invoke explicit-only skill; `-1.5` undeclared companion in `packs.json` or missing absent-companion fallback; `-1.0` one-sided handoff; `-1.0` duplicated rule owned by sibling; `-0.5` minor terminology drift with `catalog.md`/`workflows.md`/`README.md`.

### M14 Writing clarity and catalog style (`M14_writing_style`)
Plain English, short concrete sentences, zero em dashes, zero AI-slop/inflated claims, and diagnostic examples.
- **Anchors:** `10` Crisp plain English, short verbs, zero em dashes, diagnostic examples; `9` Clean prose, 1 to 2 wordy lines; `7` Wordy abstractions or brittle prescribed-fix example; `5` Prose walls, filler/inflated claims, or em dashes; `3` Confusing or unreadable text.
- **Deductions:** `-1.5` em dash in Markdown prose outside fenced code; `-1.0` dense prose wall or convoluted sentences; `-1.0` example prescribes a brittle fix instead of symptom + evidence; `-1.0` inflated claim or formulaic AI filler; `-0.5` minor wordiness or weak verbs.

### M15 Freshness, versioning, and source provenance (`M15_freshness_provenance`)
Separation of timeless `SKILL.md` procedure from dated version-sensitive facts, and full provenance for adapted material.
- **Anchors:** `10` Timeless `SKILL.md`; version/limit facts and adapted sources dated, revision-pinned, licensed, trigger-tagged (or none present); `9` Good provenance, minor missing recheck trigger/date; `7` Version/flag/harness specifics hardcoded in `SKILL.md` without date/trigger, or partial source note; `5` Stale claims or undated/unlicensed adaptations; `3` Obsolete commands/versions or unattributed copying.
- **Deductions:** `-2.0` clearly stale/broken version, CLI flag, or model claim; `-1.5` adapted material missing license, URL, or immutable revision; `-1.0` version/product/harness limits hardcoded in `SKILL.md` instead of dated ref; `-1.0` source note or dated ref missing date, local departure, or recheck trigger; `-0.5` minor provenance gap.

### M16 Behavioral and trigger evidence (`M16_behavioral_evidence`)
Measures observed runtime proof only (total deductions capped at `9.0`, floor `1.0`).
- **Trigger evidence (max `-4.0`):**
  - *Automatic:* `-4.0` no observable should/should-not trigger trace at current revision; `-2.5` partial/stale trace (`docs/verification.md` older revision or single trial); `-1.0` full 5+ pos / 5+ near-miss neg trace at current revision with minor misroutes or single harness; `0.0` clean passing full trace.
  - *Explicit-only:* `-4.0` broken/asymmetric suppression metadata; `-2.0` valid dual suppression (`check.py` clean) with no live explicit-load trace at current revision; `-0.5` valid suppression + live explicit trace on 1 harness with limit noted; `0.0` verified suppression + live trace across target harnesses.
- **Outcome / Skill-Lift evidence (max `-5.0`):**
  - `-5.0` no behavioral trial and no behavior-proving bundled script/fixture test suite;
  - `-3.5` bundled script/fixture tests pass OR uncontrolled/stale single-arm trial in `docs/verification.md`, no paired with-vs-without-skill run graded by separate judge at current revision;
  - `-2.0` paired with-vs-without-skill run at current revision lacking independent judge, boundary case, or >1 scenario;
  - `-0.5` full paired eval (common + boundary + ambiguity) with separate judge at current revision and minor limit;
  - `0.0` full paired eval with separate judge showing lift and zero regressions.
- **Evidence hygiene (max `-1.0` within 9.0 cap):** `-1.0` overstates static checks as behavioral proof or omits revision/model/harness/limits; `-0.5` minor limit omission.
- **Anchors:** `10` Current trigger proof + full independently judged paired lift + honest limits; `9` Full trigger + paired proof with minor sandbox/harness limit; `7` Partial paired eval or trigger trace + partial trial; `5` Explicit-only metadata + script tests or stale single-arm trial; `3` Script tests only without trigger trace or paired eval (`1.0` when automatic with zero script tests and zero runtime proof).
