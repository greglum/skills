# Opening questions in film and social posts

November 8, 2026 (Pacific). Focused URL assessment and local harvest on `main` at
`73ea2fd`. The unrelated untracked `.claude/` directory was outside this round.

## Source coverage

- [George Writes's November 8 post](https://x.com/georgewritess/status/2119450461300302195).
  X's public embed confirmed the author, date, and link-only post. The short link
  points to the [X Article](https://x.com/i/article/2119025103694446592).
- [FxEmbed extraction](https://api.fxtwitter.com/2/status/2119450461300302195).
  Matched the post ID and author. Read the introduction, all five checks, and the
  closing advice and promotion. Inspected the cover and all five image entities
  on X's image host. They identify the research below. No embedded posts or video
  were present. The direct reader failed, no author-published copy surfaced, and
  the in-app browser was unavailable. The article text remains secondary evidence.
- The article markets the author's services. Reuse rights are unestablished.
  The round uses original wording and no article examples, images or prompts.

## Claims and decisions

| Article section | Evidence and limit | Disposition |
| --- | --- | --- |
| Introduction, people scan the top and left and read 20–28% | [NN/g's estimate](https://www.nngroup.com/articles/how-little-do-users-read/) is based on time available on web pages. [Its eye-tracking follow-up](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) describes conditions where people scan in an F shape and other patterns. These findings do not give a LinkedIn reading percentage. | **Retain** the existing preference for concise, concrete copy. |
| 1, readers recognize their own situation | A [divided-attention experiment](https://link.springer.com/article/10.3758/BF03196169) studied hearing one's own name in a stream of speech. A [self-reference meta-analysis](https://doi.org/10.1037/0033-2909.121.3.371) reports a memory advantage that depends on how material is processed. Neither measures scrolling or supports the author's nine-in-ten claim. | **Retain** the existing audience-first brief and familiar examples. |
| 2, readers should be able to guess part of the answer | [Kang et al.](https://www.cmu.edu/dietrich/sds/docs/loewenstein/WickCandleLearning.pdf), Curiosity and Confidence Ratings, found a peak near 50% confidence on trivia. [A later experiment](https://link.springer.com/content/pdf/10.1007/s00426-023-01841-9.pdf) found that the importance of the answer also mattered. Neither supplies a target confidence level for a feed. | **Adopt** a fresh-reader check for question-led openings. Use it to diagnose clarity and fit with the actual answer. |
| 3, surprise earns another look | [Itti and Baldi](https://cseweb.ucsd.edu/classes/fa09/cse258a/papers/itti-baldi-2009.pdf), Methods and Discussion, found an association with gaze in natural video. It does not guarantee a second look at a written line. | **Retain** the explainer pattern of changing one meaningful variable in a real example. |
| 4, exact numbers seem factual | [Schindler and Yalch](https://dept.camden.rutgers.edu/business/files/Schindler-Yalch-2006.pdf) tested perceived accuracy in ads and described unjustified inferences from precise numbers. | **Reject** using numerical precision as a credibility cue. Keep the value shown by the source. |
| 5 and closing, one breath, grade six, ten drafts and half the writing time | These are the author's working preferences. No usable controlled evidence found for the cutoffs or the view claim. [YouTube's intro guidance](https://support.google.com/youtube/answer/9314415?hl=en) calls for matching the title and thumbnail and testing the intro with observed retention. | **Retain** the existing narration read-through. **Reject** the quotas and any growth forecast. |

## Applied changes

[Content marketing](../../skills/content-marketing/SKILL.md#2-make-the-channel-briefs)
now asks a fresh reader to say what question an opening promises to answer before
checking the payoff. The existing title, hook and outline review checks internal
agreement. It could miss what a reader infers from the first line alone. The change
adds a short editorial check with no schema, tool or service.

[Motion film's explainer guide](../../skills/motion-film/references/explainers.md)
already opens on a concrete case and lets viewers learn from a visible change.
Its [narration guide](../../skills/motion-film/references/narration.md) already
calls for reading speech aloud. No parallel procedure was needed.

The project trial uses a familiar staffing count, then shows how a different
definition changes its meaning. The film answers through the exercise footage.
The post gives a short example that works on its own. Both use the actual
[public exercise](https://greglum.com/jev-workshop#workforce-example).

## Validation and rechecks

`sh scripts/verify.sh` passed the catalog check (52 skills, zero errors) and
bundled tests. A blind skill/no-skill comparison, actual audience test, and new
film render were not run. A draft reading checks interpretation of this opening
only.

Process lesson: the article's images are evidence dependencies. Reading the
article text alone would have missed the exact advertising study and confused
perceived precision with measured accuracy. Recheck the article if the author
revises it. Recheck audience fit and payoff when changing channel or opening.
