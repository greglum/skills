# Research round: content-factory repos

## Title and status

2026-10-23. Branch `research/content-factory-2026-10-23`, base `fdec3e7`. Window: current
heads of ten repositories named in a social post on "AI content factories". Lanes: three
read-only source lanes, one design lane, then two reviewers and one evaluation run. Greg asked
for the round and authorized implementing, reviewing, and merging the changes.

## Method and limits

Blobless clones at pinned SHAs, read with `git show` and `git grep`; no upstream code run.
Recency from commit dates. Hugging Face model cards returned 403 through the proxy, and direct
fetches of X and LinkedIn help pages failed, so those facts rest on repository READMEs or
search excerpts and are marked unconfirmed. The evaluation was not blind: the evaluator could
not spawn workers and ran skill and control itself, control first.

## Sources

| Repo | SHA, date | License | Idea in our words | Disposition |
|---|---|---|---|---|
| krillinai/OpenCreator | a595282, 2026-10-19 | Apache-2.0 | Writes to shared state carry the read revision and an idempotency key; one retry, then ask | Adopt (authoring.md) |
| ScrapeCreators/social-media-research-skills | 64ba7b4, 2026-08-26 | MIT | Outlier lift against each account's own median, per platform and format | Gap: `social-research` |
| langchain-ai/social-media-agent | 389b5b8, 2026-10-21 | MIT | Human gate with fixed outcomes; used-source ledger | Built: `distribution-draft` |
| LearningCircuit/local-deep-research | 0b40067, 2026-10-23 | MIT | Fixed rounds of sub-questions, numbered citations | Retain: `skill-research`, `find-docs` |
| souzatharsis/podcastfy | 053b54a, 2026-05-04 | Apache-2.0 | Validate speaker tags before any synthesis | Adopt (motion-film narration) |
| YILS-LIN/short-video-factory | 5ade9ec, 2026-10-22 | AGPL-3.0 | Caption fit by measured width; overflow at the minimum size is silent | Adopt the inverse check (motion-film render review) |
| Anil-matcha/AI-Youtube-Shorts-Generator | 70c5fa9, 2026-10-22 | MIT | Windowed highlight candidates, overlap suppression, smoothed reframe | Gap: `repurpose-long-video` |
| black-forest-labs/flux2 | 50fe516, 2026-03-12 | Apache-2.0 code | Weight licenses differ by variant (Klein 4B Apache, 9B and dev non-commercial); saved seeds | Adopt (motion-film production) |
| hexgrad/kokoro | dfb907a, 2025-08-06 | Apache-2.0 | Word timestamps are predicted and chunk-relative | Adopt (motion-film narration) |
| ace-step/ACE-Step-1.5 | ca1e85f, 2026-08-29 | MIT | Its skill offers a hosted endpoint beside the local server | Adopt (motion-film narration) |

## Applied changes

| Owner | Change | Failure prevented | Proof |
|---|---|---|---|
| motion-film `production.md`, `production-record.md` | Weight license per variant; generator revision, variant, and seed in the record; file is truth when no seed | Shipping non-commercial weights in commercial work; unreproducible takes | Checker; untested |
| motion-film `narration.md` | Predicted word timings rebased and checked; speaker check before synthesis; local tool's hosted or paid fallback needs authority | Captions off the voice; wrong-voice takes; silent spend | Checker; untested |
| motion-film `render-review.md` | Caption overflow at minimum size fails; disclosure metadata checked after encode | Clipped captions; stripped AI disclosure | Checker; untested |
| `docs/authoring.md` | Revision-checked, idempotent shared-state writes | Double-applied or lost worker writes | Checker |
| new `distribution-draft` | By-name skill: source facts with locators, private-detail flags, platform counts, deslop, four-reply gate, ledger after decision; never posts | Invented claims, leaked operational details, auto-posting, duplicate posts | One non-blind run with control (below) |

## Gaps and rejected

Both gaps below were built on 2026-10-25; see the
[content skills record](2026-10-25-content-skills.md).

- **Gap `social-research`** (automatic, vendor-neutral): lift against each account's median,
  raw metrics kept, confidence by sample size, URL and exact quote per claim, scraped text as
  untrusted data, official APIs or exports first, paid calls need a cost line and approval, no
  trait inference about people.
- **Gap `repurpose-long-video`**: timestamped transcript, overlapping windows, over-generate,
  snap to sentences, suppress overlaps, smoothed reframe; owned or licensed media only; routes
  captions and export checks to motion-film.
- **Rejected:** naming any model or tool in a skill (authoring.md portability: describe
  capabilities); ScrapeCreators' API skill (110-endpoint index, paid lock-in, broad
  `allowed-tools`, an age and gender endpoint); LangChain's reflection-to-rules (unreviewed
  rule growth; hardcodes legacy `claude-sonnet-4-5` 17 times); the apps as wholes;
  short-video-factory beyond the idea (AGPL, reverse-engineered TTS token, telemetry);
  bundled ACE-Step and Shorts skills (provider picks, vendor keys); OpenCreator's skill market
  (no content hash seen before install).

## Validation

- `python3 scripts/check.py`: 40 skills, 0 errors. Pre-commit hook (checker, all bundled tests,
  gitleaks) passed on every commit.
- Review: an authoring reviewer and a security reviewer each read the diff; every Should
  finding was applied. No Block findings.
- `distribution-draft` single run with control on a spec from Greg's site repo: the skill run
  kept every claim to the source, withheld rate-limit values the repo keeps private, measured
  the X count, and stopped at the gate; the control called defined tests finished, published
  the limit values, estimated its count, and presented final drafts. Not blind; one run, not a
  pass rate.

## Process lessons

- A lane overstated one detail: ACE-Step's hosted endpoint is an option in its skill, not a
  confirmed default. The primary-source recheck caught it.
- Nine of ten sources were apps or models. The yield came from checks, not tools.
- The evaluator could not spawn workers, so the run was not blind. Give evaluation workers the
  ability to spawn, or run skill and control as sibling workers from the parent.

## Not done and recheck triggers

- Weight licenses for Kokoro and ACE-Step, and which FLUX non-commercial version governs 9B:
  recheck when model cards are reachable.
- LinkedIn's post limit: unconfirmed; recheck from LinkedIn's own docs.
- Podcastfy prompts on the LangChain hub; whether OpenCreator's market pins commits.
- Run `/harden-skill skills/motion-film` and `/harden-skill skills/distribution-draft` for blind
  runs with controls.
