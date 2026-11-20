# Adopted ideas and departures

Observed 2026-11-20. This file restates ideas only. No upstream code, prompt, template or
text was copied, and no upstream code was run. Every revision, license and paper reference
below was pinned by research lane 2026-11-20, not rechecked.

## Skills and plugins

- GoogleCloudPlatform/data-agent-kit-plugin, curate-context,
  <https://github.com/GoogleCloudPlatform/data-agent-kit-plugin>, revision `716f429`,
  Apache-2.0. Idea: items the sources do not support go to a list of open questions instead
  of into the context. Departure: here they stay in the primer as `Open` claims tied to a
  ranked question, and a checker enforces the tie.
- anthropics/knowledge-work-plugins, data-context-extractor,
  <https://github.com/anthropics/knowledge-work-plugins>, revision `0e0fcac`, Apache-2.0.
  Idea: a short fixed set of analyst interview questions. Departure: the standard prompts
  here are adapted to the domain and ranked with evidence-driven questions by decision impact.
- mattpocock/skills, domain-modeling, <https://github.com/mattpocock/skills>, revision
  `abeeaf9`, MIT. Idea: choose one term per concept and list the synonyms to avoid.
  Departure: applied to an outside subject rather than a codebase, and the checker flags an
  avoided synonym wherever it appears. The installed domain-modeling skill still owns a
  codebase's own terms and ADRs.
- openai/plugins, gather-business-context and create-data-context,
  <https://github.com/openai/plugins>, revision `981b02c`, license marked proprietary. Idea
  only, no text: rank sources, keep conflicts visible with a named person to resolve them,
  keep an evidence register, and label coverage. Departure: evidence lives in per-claim
  status tags, and conflicts become ranked questions that name the decision they unblock.

Research found no skill that builds a cited primer or turns data anomalies into an expert
question list, and found formats but no checker. That is a search result as of the
observation date, not a proof.

## Papers and methods

- Koesten et al. 2021: inspect, engage, place in context.
- Klein and Hoffman: critical decision method for expert interviews.
- BEAVER, arXiv 2409.02038; BIRD, arXiv 2305.03111; Spider 2.0, arXiv 2411.07763: external
  knowledge, join keys and column mappings are hard for agents on unfamiliar data.
- Sambasivan et al., CHI 2021: data cascades, including skipped domain experts.

Recheck trigger: a new revision of these sources, or a real project where the checker passes
notes that still misled the user.
