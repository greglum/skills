# Motion studios and Claude Code research

Reviewed October 23, 2026, against catalog revision
`fdec3e73b1a113888a19c54da4b61cd0c3c83688`. Scope: public motion skills,
developer guides, studios and Claude Code strategies, with particular attention to Opus 5.5.
This is a focused research and catalog update, not an exhaustive survey or a model benchmark.

The review covered Claude workflows, motion studios and gaps in the catalog. Adopted
recommendations were checked against primary sources.
No external skill, runtime, connector, model setting or account configuration was installed.

## What changed

The catalog already covers references, story, deterministic time, sound, scene critique,
render verification and export. This round extends the existing skills with checks for saved
editor changes, scene integration and gesture behavior. A separate studio or Opus-specific skill would duplicate them.

| Decision | Owner and concrete change | Reason |
| --- | --- | --- |
| Adopt | `ui-motion`: conditional studio round-trip reference | Pending editor changes can look correct without reaching saved source; simulated preferences can conceal missing delivered fallbacks |
| Adopt | `motion-film`: editable handoff verification in production and Remotion guidance | Selectable nodes and successful renders do not prove that copy/style and timing edits persist into export |
| Adopt | `motion-film`: replace the brief delegation paragraph with bounded scene work | Shared-input changes can invalidate other workers' scenes and evidence; integration must check moving boundaries and the joined film |
| Adopt | `animate`, `ui-motion`, `review-animations`, `find-animation-opportunities`: interaction-specific snap/inertia contract | The previous universal velocity rule rejects valid position-only swipe actions |
| Retain | Existing motion performance diagnosis and library routing | Already qualifies installed-version behavior and requires measurements; current marketing does not justify a runtime change |
| Retain | Film production gates, claims, reference decomposition and independent critique | The studio skills reviewed here overlap with this existing guidance |
| Reject | Default engine, model or effort prescription; mandatory scoring rounds, look bans and audio | These choices do not transfer across projects or establish acceptance |
| Gap | Ready-made adapter for an approved visual editor | No target project or supported editor version was supplied; a new adapter has no concrete consumer today |

## Primary sources and freshness

1. **Anthropic, [Opus 5.5 announcement](https://www.anthropic.com/claude-opus-5-5)** and
   [model overview](https://platform.claude.com/docs/en/models/opus-5-5/overview).
   Release: September 22, 2026. Confirms this is a public model, not an inferred social label.
   The release is not evidence of a particular film's quality, authorship or render success.
   Retain the user's selected model; measure any comparison on complete outputs.
2. **Diane Sarkis, [When to fold subagents into your main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)**,
   October 22, 2026. The indexed official Spanish-locale page returned English article text;
   direct fetch was unavailable. Supports independent research and verification boundaries,
   with shared context for coupled work. The scene integration contract is our application
   of that principle, not a source claim about film production.
3. **Anthropic, [Claude Code teams](https://code.claude.com/docs/en/agent-teams)** and
   [subagents](https://code.claude.com/docs/en/sub-agents).
   Worker checked living docs; no exact page revision date. Retain bounded deliverables and
   file ownership. Do not freeze experimental setup or obsolete CLI commands into this catalog.
4. **Anthropic, [Claude Motion guide](https://support.claude.com/en/articles/17454997-get-started-with-claude-motion)**.
   Living guide, observed today; no absolute publication date established. Describes coded
   animation artifacts and MP4 export, currently in beta for Team/Enterprise. This is a
   distinct product route from a Claude Code project and from Motion's Studio. Product access
   and export behavior must be rechecked for the account actually used.
5. **Matt Perry, [Introducing Motion Studio](https://motion.dev/magazine/introducing-motion-studio)**,
   September 22, 2026; [editing](https://motion.dev/docs/studio-editing) and
   [reduced-motion docs](https://motion.dev/docs/studio-reduced-motion), observed today.
   Preview changes remain drafts until applied. Reduced-motion editing has a separate mode;
   automatic adaptation can preserve delays and staggers. Current docs distinguish visual
   editing access from paid source Apply. Adopt source persistence and independent preference
   checks, without adding a subscription or integration.
6. **Remotion, [interactivity best practices](https://www.remotion.dev/docs/studio/interactivity-best-practices)**
   and [official skills](https://www.remotion.dev/docs/ai/skills), living docs observed today.
   Studio editability depends on source structure. Our addition verifies an editable handoff
   through save, fresh reopen and requested output. Match the installed version before using
   any current markup API. Exact page revision and redistribution rights not established.
7. **HeyGen, [HyperFrames workflow](https://github.com/heygen-com/hyperframes/blob/aa4b53533414e5669caf6a9910c499143bbe0465/skills/hyperframes/SKILL.md)**,
   pinned `aa4b53533414e5669caf6a9910c499143bbe0465`, commit October 22 at 22:35 UTC.
   Parent read the skill and Apache-2.0 license at that revision. Its history-aware workflow
   reinforces retaining user edits before further agent work. Keep engine-specific clip,
   registry and media contracts with HyperFrames; do not impose them on Remotion or live UI.
8. **Abdullatif, [Motion Director](https://github.com/abdullatif06/claude-motion-director/blob/07c162e7b93ce58affecf99b0517e3c6d047e7ea/SKILL.md)**,
   pinned `07c162e7b93ce58affecf99b0517e3c6d047e7ea`, commit September 29 at 00:59 UTC.
   Parent read skill and MIT license at that revision. Brief, scene and render gates are
   already covered. Reject its numerical self-score gate, mandatory review count and fixed
   aesthetic exclusions. No text or code adapted.
9. **Jakub Krehel, [Drag gestures on the web](https://jakub.kr/work/drag-gesture)**,
   with official [Motion drag](https://motion.dev/docs/react-drag) and
   [gesture docs](https://motion.dev/docs/react-gestures), observed today.
   No absolute publication dates established. The position-threshold swipe disables momentum;
   this directly contradicts our prior universal velocity rule. Adopt the policy distinction,
   scroll ownership and cancellation checks, without copying code or thresholds.
10. **Jakub Krehel, [Using AI as a design engineer](https://jakub.kr/work/using-ai-as-a-design-engineer)**
    and [skills](https://jakub.kr/skills), checked by the catalog worker. Publication dates
    unverified. Useful experiment/state/variant practice is already covered. The AI article
    names Opus 4.5; it must not be presented as an Opus 5.5 workflow.

For proprietary articles and living documentation, no open redistribution license was
established. All changes are original procedure; no upstream prompts, media or code copied.
Repository code licenses do not clear demo music, fonts or product imagery. Further leads
such as Video Shotcraft and whaleyxbt/claude-motion were worker-screened but not pinned or
adopted by the parent in this round.

## Process lessons and limits

- Existing provenance already contains October 23 motion articles and skills. Read it before
  adopting a familiar recommendation again; source novelty alone is not a catalog gap.
- Search publication labels, crawl dates and actual revision dates differ. Use the explicit
  article date or pinned commit, and mark living pages as observed rather than newly released.
- One writer integrated the results. Independent research helped locate contradictions;
  claimed quality and speed gains still need controlled end-to-end evidence.

## Validation and remaining work

| Check | Result and scope |
| --- | --- |
| Catalog validator | PASS: 39 skills, zero errors; includes frontmatter, local links/anchors, disclosure budgets and private-name checks |
| Installer/validator tests | PASS: 14 existing tests |
| Bundled skill tests | PASS: 10 metrics, 3 UI audit, 45 hardening and 5 film tests; 63 total |
| Whitespace | PASS: `git diff --check` |
| Secret scan | PASS: `gitleaks dir --no-banner --redact .`, no leaks found |
| Independent diff review | PASS: no material findings; source checks and documentation review only |
| Paired source-review probe | Both fresh agents, with the revised reviewer and without a skill, accepted the two valid release policies and found the conflicting swipe policy; 3 of 3 classifications each |
| Native quick validator | PASS for `ui-motion`, `animate` and `review-animations`; FAIL for `motion-film` because the native validator rejects its existing `compatibility` key, which this catalog supports |
| Automatic harness selection | NOT RUN; explicit loading is separate from discovery |
| Editor, browser, listening, encoded export and physical device | NOT RUN; no application or film target supplied |

The paired probe supplied the product policy and examined only release-target source. It
checks that the revised reviewer can apply that contract without demanding universal inertia.
The no-skill control did equally well; this does not establish a skill advantage or a general
motion-quality gain. No maintained tests were added for wording or framework behavior.

Static checks prove catalog structure and regression checks, not automatic selection,
smoother animation or export parity.
No rendered film, real editor round trip or physical-device gesture trial is part of this
documentation update.

Recheck the studio contract when installed versions, source persistence, reduced-motion support
or access terms change. Recheck delegation when shared inputs or harness behavior change.
